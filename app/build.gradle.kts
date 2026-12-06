plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

val releaseKeystorePath = providers.environmentVariable("STEEL_FRONTIER_KEYSTORE_PATH").orNull
val releaseStorePassword = providers.environmentVariable("STEEL_FRONTIER_STORE_PASSWORD").orNull
val releaseKeyAlias = providers.environmentVariable("STEEL_FRONTIER_KEY_ALIAS").orNull
val releaseKeyPassword = providers.environmentVariable("STEEL_FRONTIER_KEY_PASSWORD").orNull
val releaseSigningConfigured = listOf(
    releaseKeystorePath,
    releaseStorePassword,
    releaseKeyAlias,
    releaseKeyPassword
).all { !it.isNullOrBlank() }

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
            if (releaseSigningConfigured) {
                signingConfig = signingConfigs.getByName("release")
            }
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

val verifyReleaseSigning = tasks.register("verifyReleaseSigning") {
    doLast {
        check(releaseSigningConfigured) {
            "Release signing secrets are missing. Configure all four STEEL_FRONTIER GitHub Actions secrets before building a release APK."
        }
        check(file(releaseKeystorePath!!).isFile) {
            "Release keystore file does not exist at STEEL_FRONTIER_KEYSTORE_PATH."
        }
    }
}

tasks.configureEach {
    if (name == "preReleaseBuild") {
        dependsOn(verifyReleaseSigning)
    }
}
