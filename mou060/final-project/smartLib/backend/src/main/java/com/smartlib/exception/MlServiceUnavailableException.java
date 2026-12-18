package com.smartlib.exception;

import org.springframework.http.HttpStatus;

/** 503: the genre prediction service could not give a usable answer. Genre can still be entered manually. */
public class MlServiceUnavailableException extends ApiException {

    public MlServiceUnavailableException(String message, Throwable cause) {
        super(HttpStatus.SERVICE_UNAVAILABLE, message, cause);
    }

    public MlServiceUnavailableException(String message) {
        super(HttpStatus.SERVICE_UNAVAILABLE, message);
    }
}
