ARG image_debian
FROM ${image_debian}
ARG CodeUnitVersion
ARG PipIndexUrlArguments
# JDKs: required by the Android-Gradle-Plugin (the toolchain flutter's "appbundle"-build uses). Pinned the same way as
# SCBuilder pins them (see Other/Resources/Dependencies/JDK<major>/Version.txt): the exact temurin-build of every
# selectable java-major-version (e.g. "25.0.4+7") is passed in by Other/Build/Build.py.
ARG Java17BuildVersion
ARG Java21BuildVersion
ARG Java25BuildVersion
# Temurin-architecture-token for the platform the image is built for (x64 or aarch64).
ARG PlatformForJavaVersion=x64
# tool-versions: the values are passed in by the build (Other/Build/Build.py) from the corresponding
# Other/Resources/Dependencies/<Tool>/Version.txt-file, same convention as in SCBuilder.
ARG FlutterVersion
ARG AndroidCmdlineToolsVersion
ARG AndroidPlatformVersion
ARG AndroidBuildToolsVersion
ARG AndroidNdkVersion
ARG ScriptCollectionVersion
LABEL version=${CodeUnitVersion}
ENV ISRUNNINGINCONTAINER="true"

#install essential tools. This image only contains what is required to run flutter's "appbundle" (Android)-build on
#behalf of a remote client (see ScriptCollection's TFCPS_RemoteBuild). Unlike SCBuilder it is not a general-purpose
#build-pipeline-image, so it deliberately does not install dotnet, node, rust, go, docker, the ai-clis etc.
RUN mkdir /Workspace && \
    mkdir /Workspace/Tools && \
    apt-get update && \
    apt-get install -y ca-certificates curl git unzip python3 python3-pip python3-venv ripgrep fd-find bat tree less vim && \
    ln -s /usr/bin/fdfind /usr/local/bin/fd && \
    ln -s /usr/bin/batcat /usr/local/bin/bat && \
    rm -rf /var/lib/apt/lists/*

#the download-caches of gradle and pub are placed in an explicit folder-tree instead of wherever the tools would put them
#by default (which depends on $HOME and, for pub, on the dart-version). A deployment mounts these two folders as volumes:
#they are pure caches, but without them every job re-downloads the gradle-distribution the project's gradle-wrapper asks
#for plus all maven- and pub-packages of the app, which is several hundred megabytes per job.
#$GRADLE_USER_HOME is additionally the folder whose gradle.properties overrules the one of the built repository, which is
#what EntryPoint.sh uses to keep a build inside the memory-limit of this container - see the comment there.
ENV GRADLE_USER_HOME="/Caches/gradle"
ENV PUB_CACHE="/Caches/pub"
RUN mkdir -p "${GRADLE_USER_HOME}" "${PUB_CACHE}"

#install java (Eclipse-Temurin), required by the Android-Gradle-Plugin. Installed from the Temurin-tarball, same
#mechanism/pins/folders as in SCBuilder: the JDKs of java 17, 21 and 25 are installed side by side into
#/usr/local/java/<major>, so a job can select the java-version of the app it builds. These folders are a stable interface
#towards the clients.
#Selecting a java-version: the client sets the environment-variable JAVA_HOME of its job to the folder of that JDK (e.g.
#JAVA_HOME=/usr/local/java/17, see "Java-version of a job" in the article "Running the runner"). The value has to be the
#literal path, because the environment-variables of a job are not expanded. When nothing is selected, java 25 is used.
#/usr/local/java/bin (which is in PATH) does not contain a JDK but one launcher per JDK-tool ("java", "javac", "keytool", ...)
#which runs that tool of the JDK in JAVA_HOME. This way "java" in PATH follows the selection too and not only the tools which
#evaluate JAVA_HOME themselves (gradle, flutter), so a job can never run with two different java-versions mixed.
RUN install_jdk() { \
        java_major_version="$1" && \
        java_build_version="$2" && \
        java_asset_version="$(echo "${java_build_version}" | tr '+' '_')" && \
        curl -fsSL "https://github.com/adoptium/temurin${java_major_version}-binaries/releases/download/jdk-${java_build_version}/OpenJDK${java_major_version}U-jdk_${PlatformForJavaVersion}_linux_hotspot_${java_asset_version}.tar.gz" -o /tmp/java.tar.gz && \
        mkdir -p "/usr/local/java/${java_major_version}" && \
        tar -C "/usr/local/java/${java_major_version}" --strip-components=1 -xzf /tmp/java.tar.gz && \
        rm /tmp/java.tar.gz; \
    } && \
    install_jdk 17 "${Java17BuildVersion}" && \
    install_jdk 21 "${Java21BuildVersion}" && \
    install_jdk 25 "${Java25BuildVersion}" && \
    printf '%s\n' '#!/bin/sh' '# Runs the JDK-tool this file is called as, from the JDK which JAVA_HOME selects (see the Dockerfile).' 'exec "${JAVA_HOME}/bin/$(basename "$0")" "$@"' > /usr/local/java/RunToolOfSelectedJdk.sh && \
    chmod +x /usr/local/java/RunToolOfSelectedJdk.sh && \
    mkdir -p /usr/local/java/bin && \
    for tool_file in /usr/local/java/17/bin/* /usr/local/java/21/bin/* /usr/local/java/25/bin/*; do \
        ln -sf /usr/local/java/RunToolOfSelectedJdk.sh "/usr/local/java/bin/$(basename "${tool_file}")" || exit 1; \
    done
ENV JAVA_HOME_17="/usr/local/java/17"
ENV JAVA_HOME_21="/usr/local/java/21"
ENV JAVA_HOME_25="/usr/local/java/25"
ENV JAVA_HOME="${JAVA_HOME_25}"
ENV PATH="/usr/local/java/bin:${PATH}"

#install flutter (same mechanism SCBuilder used). Only the android-artifacts are precached (this runner never builds
#the web-/windows-/linux-desktop-targets).
WORKDIR /Workspace/Tools
ENV PATH="/Workspace/Tools/flutter/bin:/Workspace/Tools/flutter/bin/cache/dart-sdk/bin:${PATH}"
RUN git clone https://github.com/flutter/flutter.git -b ${FlutterVersion} --depth 1 && \
    dart --disable-analytics && \
    flutter precache --android && \
    flutter config --no-analytics && \
    flutter doctor -v

#install the android-sdk (required for "flutter build appbundle"). The command-line-tools are pinned via
#AndroidCmdlineToolsVersion (see Other/Resources/Dependencies/AndroidCmdlineTools/Version.txt); the platform-,
#build-tools- and ndk-versions (AndroidPlatformVersion/AndroidBuildToolsVersion/AndroidNdkVersion, see the sibling
#Dependencies-folders) are pre-installed too, so a build does not have to download them (several hundred MB to a few GB)
#on every job. The Flutter-Gradle-plugin picks the compileSdkVersion, the targetSdkVersion and the ndkVersion of an app
#itself and changes them from Flutter-release to Flutter-release, so both pins have to be checked whenever
#FlutterVersion is bumped. They do not have to be determined by running a build for it: the plugin states them in
#"packages/flutter_tools/gradle/src/main/kotlin/FlutterExtension.kt" of the flutter-repository, where "compileSdkVersion"
#is the platform-version to pin here and "ndkVersion" is the ndk-version (checked for 3.50.1, which states 36 and
#28.2.13676358). The build-tools-version is not stated by flutter: it is the one the Android-Gradle-plugin of the built
#app asks for, so it follows that plugin and not the Flutter-release.
#The SDK-licenses are accepted regardless (accepting them otherwise needs an interactive confirmation) and
#$ANDROID_HOME stays writable, so the Android-Gradle-Plugin's own SDK-auto-download still covers any further package a
#future Flutter-bump needs before this pin is updated - the pre-install here is a cache, not a hard requirement.
ENV ANDROID_HOME="/Workspace/Tools/android-sdk"
ENV ANDROID_SDK_ROOT="${ANDROID_HOME}"
ENV PATH="${ANDROID_HOME}/cmdline-tools/latest/bin:${ANDROID_HOME}/platform-tools:${PATH}"
RUN mkdir -p "${ANDROID_HOME}/cmdline-tools" && \
    curl -fsSL "https://dl.google.com/android/repository/commandlinetools-linux-${AndroidCmdlineToolsVersion}_latest.zip" -o /tmp/android-cmdline-tools.zip && \
    unzip -q /tmp/android-cmdline-tools.zip -d "${ANDROID_HOME}/cmdline-tools" && \
    mv "${ANDROID_HOME}/cmdline-tools/cmdline-tools" "${ANDROID_HOME}/cmdline-tools/latest" && \
    rm /tmp/android-cmdline-tools.zip && \
    yes | sdkmanager --licenses > /dev/null && \
    sdkmanager --install "platform-tools" "platforms;android-${AndroidPlatformVersion}" "build-tools;${AndroidBuildToolsVersion}" "ndk;${AndroidNdkVersion}" && \
    sdkmanager --version && \
    flutter doctor -v

#install scriptcollection. Needed here for the SCTaskRunnerServer this image's entrypoint runs (see
#EntryPoint.sh/SCTaskRunnerAndroidCore.py) - unlike SCBuilder, this image never runs the build-pipeline of another
#repository, so scriptcollection is only used as the server-library.
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir ${PipIndexUrlArguments} scriptcollection==${ScriptCollectionVersion}

#copy the entrypoint and the server-launcher. See EntryPoint.sh/SCTaskRunnerAndroidCore.py for the runtime-behaviour and
#the SCTaskRunner_*-environment-variables it reads.
COPY SCTaskRunnerAndroid/EntryPoint.sh /usr/local/bin/EntryPoint.sh
COPY SCTaskRunnerAndroid/SCTaskRunnerAndroidCore.py /usr/local/bin/SCTaskRunnerAndroidCore.py
COPY SCTaskRunnerAndroid/HealthCheck.sh /usr/local/bin/HealthCheck.sh
RUN chmod +x /usr/local/bin/EntryPoint.sh /usr/local/bin/HealthCheck.sh
HEALTHCHECK --interval=30s --timeout=20s --start-period=2m CMD /usr/local/bin/HealthCheck.sh

ENTRYPOINT ["/usr/local/bin/EntryPoint.sh"]
