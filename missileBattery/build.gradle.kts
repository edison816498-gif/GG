plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

val releaseKeystorePath = providers.environmentVariable("STEEL_FRONTIER_KEYSTORE_PATH").orNull
val releaseStorePassword = providers.environmentVariable("STEEL_FRONTIER_STORE_PASSWORD").orNull
val releaseKeyAlias = providers.environmentVariable("STEEL_FRONTIER_KEY_ALIAS").orNull
val releaseKeyPassword = providers.environmentVariable("STEEL_FRONTIER_KEY_PASSWORD").orNull
val releaseSigningConfigured = listOf(releaseKeystorePath, releaseStorePassword, releaseKeyAlias, releaseKeyPassword).all { !it.isNullOrBlank() }

android {
    namespace = "com.kafka.missilebattery"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.kafka.missilebattery"
        minSdk = 23
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"
    }
    signingConfigs {
        if (releaseSigningConfigured) {
            create("release") {
                storeFile = file(releaseKeystorePath!!)
                storePassword = releaseStorePassword
                keyAlias = releaseKeyAlias
                keyPassword = releaseKeyPassword
            }
        }
    }
    buildTypes {
        getByName("release") {
            if (releaseSigningConfigured) signingConfig = signingConfigs.getByName("release")
            isMinifyEnabled = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
