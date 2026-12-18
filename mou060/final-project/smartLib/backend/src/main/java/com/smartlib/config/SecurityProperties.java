package com.smartlib.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;

@ConfigurationProperties(prefix = "smartlib.security")
public record SecurityProperties(String jwtSecret, Duration jwtExpiration) {
}
