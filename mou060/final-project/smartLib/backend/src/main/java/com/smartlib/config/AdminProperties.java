package com.smartlib.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "smartlib.admin")
public record AdminProperties(String email, String password, String name) {
}
