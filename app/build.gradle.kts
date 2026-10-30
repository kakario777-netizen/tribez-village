plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// GitHub 자동 빌드 번호를 버전 코드로 써서, 새 빌드가 항상 이전 것 위에 덮어 설치되게 함
val buildNumber = (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInt()

android {
    namespace = "com.kakario.tribevillage"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.kakario.tribevillage"
        minSdk = 26
        targetSdk = 34
        versionCode = 100 + buildNumber
        versionName = "0.2.$buildNumber"
    }

    // 고정 테스트 서명 키: 빌드마다 서명이 같아서 삭제 없이 업데이트 설치 가능
    signingConfigs {
        create("fixed") {
            storeFile = file("tribe-test.keystore")
            storePassword = "tribe1234"
            keyAlias = "tribe"
            keyPassword = "tribe1234"
        }
    }

    buildTypes {
        debug {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("fixed")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}
