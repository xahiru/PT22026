package com.smartlib.support;

import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.concurrent.atomic.AtomicReference;

/** Tiny real HTTP server standing in for the Python ML service, so timeouts and status codes are genuine. */
public class StubMlServer implements AutoCloseable {

    private final HttpServer server;
    private final AtomicReference<Reply> reply = new AtomicReference<>(new Reply(200, "{}", Duration.ZERO));
    private final AtomicReference<String> lastRequestBody = new AtomicReference<>();

    public StubMlServer() throws IOException {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/predict", exchange -> {
            lastRequestBody.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
            Reply r = reply.get();
            try {
                Thread.sleep(r.delay().toMillis());
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
            byte[] body = r.body().getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().add("Content-Type", "application/json");
            try {
                exchange.sendResponseHeaders(r.status(), body.length);
                try (OutputStream out = exchange.getResponseBody()) {
                    out.write(body);
                }
            } catch (IOException ignored) {
                // Client gave up (timeout test).
            }
        });
        server.start();
    }

    public String url() {
        return "http://127.0.0.1:" + server.getAddress().getPort();
    }

    public void reply(int status, String body) {
        reply.set(new Reply(status, body, Duration.ZERO));
    }

    public void replySlowly(Duration delay, String body) {
        reply.set(new Reply(200, body, delay));
    }

    public String lastRequestBody() {
        return lastRequestBody.get();
    }

    @Override
    public void close() {
        server.stop(0);
    }

    private record Reply(int status, String body, Duration delay) {
    }
}
