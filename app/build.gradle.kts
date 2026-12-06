plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.kafka.steelfrontier"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.kafka.steelfrontier.idle"
        minSdk = 23
        targetSdk = 35
        versionCode = 5
        versionName = "0.3.1"
    }

    signingConfigs {
        create("release") {
            val keystorePath = System.getenv("STEEL_FRONTIER_KEYSTORE_PATH")
                ?: error("STEEL_FRONTIER_KEYSTORE_PATH is required for release signing")
            storeFile = file(keystorePath)
            storePassword = System.getenv("STEEL_FRONTIER_STORE_PASSWORD")
                ?: error("STEEL_FRONTIER_STORE_PASSWORD is required")
            keyAlias = System.getenv("STEEL_FRONTIER_KEY_ALIAS")
                ?: error("STEEL_FRONTIER_KEY_ALIAS is required")
            keyPassword = System.getenv("STEEL_FRONTIER_KEY_PASSWORD")
                ?: error("STEEL_FRONTIER_KEY_PASSWORD is required")
        }
    }

    buildTypes {
        getByName("release") {
            signingConfig = signingConfigs.getByName("release")
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
