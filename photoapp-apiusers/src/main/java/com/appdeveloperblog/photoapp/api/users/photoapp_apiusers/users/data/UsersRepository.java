package com.appdeveloperblog.photoapp.api.users.photoapp_apiusers.users.data;

import org.springframework.data.repository.CrudRepository;
import java.util.List;

public interface UsersRepository extends CrudRepository<UserEntity, Long> {
    UserEntity findByEmail(String email);
}
