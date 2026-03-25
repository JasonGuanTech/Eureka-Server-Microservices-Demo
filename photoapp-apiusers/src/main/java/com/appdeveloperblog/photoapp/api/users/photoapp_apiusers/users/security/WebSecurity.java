package com.appdeveloperblog.photoapp.api.users.photoapp_apiusers.users.security;

import org.springframework.core.env.Environment; // ✅ 注意这里：Spring 的 Environment，不是 Hibernate 的！
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.config.annotation.authentication.builders.AuthenticationManagerBuilder;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.access.expression.WebExpressionAuthorizationManager;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;
import org.springframework.security.web.util.matcher.AntPathRequestMatcher;

import com.appdeveloperblog.photoapp.api.users.photoapp_apiusers.users.service.UserService;

@Configuration
public class WebSecurity {

    private final UserService userService;
    private final BCryptPasswordEncoder bCryptPasswordEncoder;
    private final Environment environment;

    public WebSecurity(UserService userService,
            BCryptPasswordEncoder bCryptPasswordEncoder,
            Environment environment) {
        this.userService = userService;
        this.bCryptPasswordEncoder = bCryptPasswordEncoder;
        this.environment = environment;
    }

    @Bean
    protected SecurityFilterChain configure(HttpSecurity http) throws Exception {

        http.csrf(csrf -> csrf.disable());
        http.sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS));
        http.headers(h -> h.frameOptions(f -> f.sameOrigin()));

        String gatewayIp = environment.getProperty("gateway.ip", "127.0.0.1");

        http.authorizeHttpRequests(authz -> authz
                .requestMatchers("/h2/**").permitAll()
                .requestMatchers("/users/**")
                .access(new WebExpressionAuthorizationManager("hasIpAddress('" + gatewayIp + "')"))
                .anyRequest().authenticated());

        // ✅ 先配置 builder，再 build 出 AuthenticationManager
        AuthenticationManagerBuilder builder = http.getSharedObject(AuthenticationManagerBuilder.class);
        builder.userDetailsService(userService).passwordEncoder(bCryptPasswordEncoder);
        AuthenticationManager authenticationManager = builder.build();

        // ✅ 将你的自定义认证过滤器挂到 UsernamePasswordAuthenticationFilter 之前
        AuthenticationFilter authFilter = new AuthenticationFilter(authenticationManager);
        // 如果你的过滤器有特定处理路径，记得设置：authFilter.setFilterProcessesUrl("/login");
        http.addFilterBefore(authFilter, UsernamePasswordAuthenticationFilter.class);

        // 可选：声明给 HttpSecurity 使用的 AuthenticationManager
        // http.authenticationManager(authenticationManager);

        return http.build();
    }
}
// Use the following to debug
// @Bean
// SecurityFilterChain security(HttpSecurity http) throws Exception {
// http.csrf(csrf -> csrf.disable())
// .authorizeHttpRequests(a -> a
// .requestMatchers("/h2/**", "/users/status/check",
// "/users/whoami").permitAll()
// .anyRequest().authenticated())
// .headers(h -> h.frameOptions(f -> f.sameOrigin()))
// .sessionManagement(s ->
// s.sessionCreationPolicy(SessionCreationPolicy.STATELESS));
// return http.build();
// }
