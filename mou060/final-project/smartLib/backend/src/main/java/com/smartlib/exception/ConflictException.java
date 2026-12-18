package com.smartlib.exception;

import org.springframework.http.HttpStatus;

/** 409: the request is valid but clashes with current state (no copies left, duplicate email, ...). */
public class ConflictException extends ApiException {

    public ConflictException(String message) {
        super(HttpStatus.CONFLICT, message);
    }
}
