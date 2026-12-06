// Bíblia Traduzida - app Android (WebView que abre a tela única app/ui).
// A pasta app/ui é copiada para os assets em cada build (tarefa copiarUi); não duplique à mão.
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
}

val pastaUi = rootProject.file("../ui")
val assetsGerados = layout.buildDirectory.dir("bibliaAssets")

val copiarUi = tasks.register<Sync>("copiarUi") {
    from(pastaUi)
    into(assetsGerados.map { it.dir("ui") })
}

android {
    namespace = "br.app.biblialivre.bibliatraduzida"
    compileSdk = 34

    defaultConfig {
        // ID próprio: instala junto com a Bíblia ARC-1911 e o Quiz Bíblico.
        applicationId = "br.app.biblialivre.bibliatraduzida"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    kotlinOptions {
        jvmTarget = "11"
    }
    sourceSets {
        getByName("main") {
            assets.srcDir(assetsGerados)
        }
    }
}

tasks.named("preBuild") { dependsOn(copiarUi) }
tasks.matching { it.name.endsWith("Assets") || it.name.startsWith("lint") }.configureEach {
    if (name != "copiarUi") dependsOn(copiarUi)
}
