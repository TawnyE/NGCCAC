package ngccac.open;

import org.bukkit.Bukkit;
import org.bukkit.command.*;
import org.bukkit.entity.Player;
import org.bukkit.event.*;
import org.bukkit.event.entity.EntityDamageByEntityEvent;
import org.bukkit.event.player.PlayerMoveEvent;
import org.bukkit.plugin.java.JavaPlugin;
import org.bukkit.util.Vector;

import java.io.File;
import java.net.URI;
import java.net.http.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * The collector. That's all this jar is, on purpose.
 *
 * It watches rotations and hits during combat, packs 10 seconds into
 * a window, and asks the handler "does this aim look dodgy?". All the
 * brains live handler-side so you can retrain without rebuilding a jar
 * and so players never download your detection logic. If you put the
 * model in here, cheaters will read it. Don't.
 *
 * Known limit, stated plainly: this uses Bukkit move events, so it
 * sees server-side rotations. Silent-aim cheats that only lie in
 * packets are mostly invisible to it. The closed NGCCAC solves that
 * with PacketEvents; wiring that in is a great first upgrade and the
 * docs explain where it would slot in.
 */
public final class OpenPlugin extends JavaPlugin implements Listener, CommandExecutor {
    private final Map<UUID, Window> windows = new ConcurrentHashMap<>();
    private final HttpClient http = HttpClient.newHttpClient();
    private volatile String recordingLabel = null;

    private static final class Window {
        final List<Double> yaw = new ArrayList<>(), pitch = new ArrayList<>(), hitErr = new ArrayList<>();
        float lastYaw, lastPitch; long started = System.currentTimeMillis(); boolean primed;
    }

    @Override public void onEnable() {
        saveDefaultConfig();
        getServer().getPluginManager().registerEvents(this, this);
        Objects.requireNonNull(getCommand("ngccacopen")).setExecutor(this);
        long ticks = 20L * Math.max(5, getConfig().getInt("window-seconds", 10));
        getServer().getScheduler().runTaskTimer(this, this::flush, ticks, ticks);
        getLogger().info("NGCCAC-Open collector on. Handler: " + handlerUrl());
    }

    private String handlerUrl() { return getConfig().getString("handler-url", "http://127.0.0.1:8765"); }

    @EventHandler(ignoreCancelled = true)
    public void onMove(PlayerMoveEvent e) {
        Window w = windows.computeIfAbsent(e.getPlayer().getUniqueId(), k -> new Window());
        float yaw = e.getTo().getYaw(), pitch = e.getTo().getPitch();
        if (w.primed) { w.yaw.add((double) wrap(yaw - w.lastYaw)); w.pitch.add((double) (pitch - w.lastPitch)); }
        w.lastYaw = yaw; w.lastPitch = pitch; w.primed = true;
    }

    @EventHandler(ignoreCancelled = true)
    public void onHit(EntityDamageByEntityEvent e) {
        if (!(e.getDamager() instanceof Player p)) return;
        Window w = windows.computeIfAbsent(p.getUniqueId(), k -> new Window());
        Vector look = p.getEyeLocation().getDirection();
        Vector to = e.getEntity().getLocation().toVector().subtract(p.getEyeLocation().toVector()).normalize();
        w.hitErr.add(Math.toDegrees(Math.acos(Math.max(-1, Math.min(1, look.dot(to))))));
    }

    private static float wrap(float d) { while (d > 180) d -= 360; while (d < -180) d += 360; return d; }

    private String windowJson(String subject, Window w) {
        return "{\"subject\":\"" + subject + "\",\"yaw_deltas\":" + w.yaw
             + ",\"pitch_deltas\":" + w.pitch + ",\"hit_angle_errors\":" + w.hitErr + "}";
    }

    /** Send every window with enough combat in it, then start fresh. */
    private void flush() {
        List<String> batch = new ArrayList<>();
        windows.forEach((id, w) -> {
            if (w.yaw.size() >= 40 && !w.hitErr.isEmpty()) {
                Player p = Bukkit.getPlayer(id);
                String name = p == null ? id.toString() : p.getName();
                String json = windowJson(name, w);
                batch.add(json);
                if (recordingLabel != null) record(recordingLabel, json);
            }
        });
        windows.clear();
        if (batch.isEmpty()) return;
        String body = "{\"windows\":[" + String.join(",", batch) + "]}";
        HttpRequest req = HttpRequest.newBuilder(URI.create(handlerUrl() + "/v1/windows"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body)).build();
        http.sendAsync(req, HttpResponse.BodyHandlers.ofString()).thenAccept(res -> {
            if (res.statusCode() != 200 || !getConfig().getBoolean("alerts", true)) return;
            // Deliberately dumb parsing: the handler reply shape is ours.
            for (String part : res.body().split("\\{")) {
                if (part.contains("\"flagged\":true")) {
                    String subject = part.split("\"subject\":\"")[1].split("\"")[0];
                    Bukkit.getScheduler().runTask(this, () -> Bukkit.getOnlinePlayers().stream()
                        .filter(pl -> pl.hasPermission("ngccacopen.alerts"))
                        .forEach(pl -> pl.sendMessage("[NGCCAC-Open] " + subject + " aim window flagged - review, do not auto-ban")));
                }
            }
        }).exceptionally(ex -> { getLogger().warning("handler unreachable: " + ex.getMessage()); return null; });
    }

    /** Local labelled recording: your training data, your disk, nobody else's. */
    private void record(String label, String windowJson) {
        try {
            File dir = new File(getDataFolder(), "recordings"); dir.mkdirs();
            Files.writeString(dir.toPath().resolve("labelled.jsonl"),
                "{\"label\":\"" + label + "\",\"window\":" + windowJson + "}\n",
                StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (Exception ex) { getLogger().warning("record failed: " + ex.getMessage()); }
    }

    @Override public boolean onCommand(CommandSender s, Command c, String label, String[] args) {
        if (args.length == 0) { s.sendMessage("/ngccacopen <status|reload|record legit|record cheat|record stop>"); return true; }
        switch (args[0].toLowerCase()) {
            case "status" -> s.sendMessage("handler=" + handlerUrl() + " windows=" + windows.size()
                    + " recording=" + (recordingLabel == null ? "off" : recordingLabel));
            case "reload" -> { reloadConfig(); s.sendMessage("reloaded"); }
            case "record" -> {
                if (!s.hasPermission("ngccacopen.record")) { s.sendMessage("no permission"); return true; }
                recordingLabel = (args.length > 1 && (args[1].equals("legit") || args[1].equals("cheat"))) ? args[1] : null;
                s.sendMessage("recording=" + (recordingLabel == null ? "off" : recordingLabel));
            }
            default -> s.sendMessage("unknown subcommand");
        }
        return true;
    }
}
