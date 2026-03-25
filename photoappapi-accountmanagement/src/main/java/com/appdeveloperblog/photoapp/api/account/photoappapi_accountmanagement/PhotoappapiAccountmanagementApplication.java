package com.appdeveloperblog.photoapp.api.account.photoappapi_accountmanagement;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.cloud.client.discovery.EnableDiscoveryClient;

@SpringBootApplication
@EnableDiscoveryClient
public class PhotoappapiAccountmanagementApplication {

	public static void main(String[] args) {
		SpringApplication.run(PhotoappapiAccountmanagementApplication.class, args);
	}

}
