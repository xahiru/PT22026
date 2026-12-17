package com.smartlib.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

/** Python genre service. Defaults follow the ML README: 1 s to connect, 3 s for the answer. */
@ConfigurationProperties(prefix = "ml.service")
public record MlServiceProperties(String url, Duration connectTimeout, Duration readTimeout) {

    public MlServiceProperties {
        connectTimeout = connectTimeout == null ? Duration.ofSeconds(1) : connectTimeout;
        readTimeout = readTimeout == null ? Duration.ofSeconds(3) : readTimeout;
    }
}
