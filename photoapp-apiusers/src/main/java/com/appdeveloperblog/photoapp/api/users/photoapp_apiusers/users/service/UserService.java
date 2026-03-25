package com.appdeveloperblog.photoapp.api.users.photoapp_apiusers.users.service;

import org.springframework.security.core.userdetails.UserDetailsService;

import com.appdeveloperblog.photoapp.api.users.photoapp_apiusers.users.shared.UserDto;

public interface UserService extends UserDetailsService {
    UserDto createUser(UserDto userDetails);

}
