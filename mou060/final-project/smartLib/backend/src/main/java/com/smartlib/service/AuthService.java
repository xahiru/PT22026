package com.smartlib.service;

import com.smartlib.dto.auth.AuthResponse;
import com.smartlib.dto.auth.LoginRequest;
import com.smartlib.dto.auth.RegisterRequest;
import com.smartlib.dto.auth.UserResponse;
import com.smartlib.entity.Role;
import com.smartlib.entity.User;
import com.smartlib.exception.ConflictException;
import com.smartlib.exception.ResourceNotFoundException;
import com.smartlib.repository.UserRepository;
import com.smartlib.security.JwtService;
import com.smartlib.security.UserPrincipal;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.Locale;

@Service
public class AuthService {

    private final UserRepository users;
    private final PasswordEncoder passwordEncoder;
    private final AuthenticationManager authenticationManager;
    private final JwtService jwtService;

    public AuthService(UserRepository users, PasswordEncoder passwordEncoder,
                       AuthenticationManager authenticationManager, JwtService jwtService) {
        this.users = users;
        this.passwordEncoder = passwordEncoder;
        this.authenticationManager = authenticationManager;
        this.jwtService = jwtService;
    }

    @Transactional
    public AuthResponse register(RegisterRequest request) {
        String email = normalizeEmail(request.email());
        if (users.existsByEmailIgnoreCase(email)) {
            throw new ConflictException("An account with this email already exists");
        }
        User user;
        try {
            user = users.saveAndFlush(new User(request.name().trim(), email,
                    passwordEncoder.encode(request.password()), Role.USER));
        } catch (DataIntegrityViolationException e) {
            // Lost a race with a concurrent registration of the same email (unique constraint).
            throw new ConflictException("An account with this email already exists");
        }
        return tokenFor(user);
    }

    /** Wrong email and wrong password both surface as the same 401, so accounts can't be enumerated. */
    @Transactional(readOnly = true)
    public AuthResponse login(LoginRequest request) {
        Authentication auth = authenticationManager.authenticate(
                new UsernamePasswordAuthenticationToken(normalizeEmail(request.email()), request.password()));
        UserPrincipal principal = (UserPrincipal) auth.getPrincipal();
        User user = users.findById(principal.getId())
                .orElseThrow(() -> new ResourceNotFoundException("User", principal.getId()));
        return tokenFor(user);
    }

    @Transactional(readOnly = true)
    public UserResponse currentUser(Long userId) {
        return users.findById(userId)
                .map(UserResponse::from)
                .orElseThrow(() -> new ResourceNotFoundException("User", userId));
    }

    private AuthResponse tokenFor(User user) {
        JwtService.IssuedToken token = jwtService.issue(UserPrincipal.from(user));
        return new AuthResponse(token.token(), token.expiresAt(), UserResponse.from(user));
    }

    static String normalizeEmail(String email) {
        return email.trim().toLowerCase(Locale.ROOT);
    }
}
