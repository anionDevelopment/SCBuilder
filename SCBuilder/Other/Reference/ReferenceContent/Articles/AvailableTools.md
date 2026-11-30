# Available tools

This document lists the tools available in the SCBuilder image, based on [SCBuilder/Dockerfile](../../../../SCBuilder/Dockerfile).

## Base packages (apt)

The image installs the following Debian packages:

- curl
- git
- wget
- nano
- gnupg
- python3
- python3-pip
- python3-venv
- nodejs
- npm
- unzip
- xz-utils
- zip
- libglu1-mesa
- clang
- cmake
- ninja-build
- pkg-config
- libgtk-3-dev
- ca-certificates

## Java

- Eclipse Temurin JDKs of java 17, 21 and 25 (see the `JDK17`/`JDK21`/`JDK25`-dependency-folders for the exact builds),
  installed side by side into `/usr/local/java/17`, `/usr/local/java/21` and `/usr/local/java/25`.
- `maven`

### Selecting the java-version of a build

The JDK which a build uses is the one `JAVA_HOME` points to. When nothing is selected, `JAVA_HOME` is
`/usr/local/java/25`. To build with another java-version, set `JAVA_HOME` for the build to the folder of that JDK, for
example `JAVA_HOME=/usr/local/java/17` (for example as `-e JAVA_HOME=/usr/local/java/17` when the container is started).
The folders are also available as the environment-variables `JAVA_HOME_17`, `JAVA_HOME_21` and `JAVA_HOME_25`.

`/usr/local/java/bin` (which is in `PATH`) contains one launcher per JDK-tool (`java`, `javac`, `keytool`, ...) which runs
that tool of the JDK in `JAVA_HOME`. So `java` in `PATH` follows the selection too, not only the tools which evaluate
`JAVA_HOME` themselves (maven, gradle, flutter).

Every JDK uses the shared trust-store `/etc/ssl/certs/java/cacerts`, so the trusted root-CA-certificates of the host are
trusted regardless of the selected java-version.

## Node tooling

- @angular/cli (global npm install)

## Python tooling

- Python virtual environment at /opt/venv
- scriptcollection (installed via pip in /opt/venv)

## Container tooling

Installed from Docker's Debian repository:

- docker-ce
- docker-ce-cli
- containerd.io
- docker-buildx-plugin
- docker-compose-plugin

## .NET tooling

- dotnet-sdk

Global dotnet tools:

- GitVersion.Tool (also linked as gitversion)
- dotnet-reportgenerator-globaltool
- docfx
- dotnet-t4
- CycloneDX
- swashbuckle.aspnetcore.cli

Rust (installed with rustup):

- cargo and rustc
- clippy (`cargo clippy`)
- llvm-tools-preview
- cargo-llvm-cov (`cargo llvm-cov`)
- cargo-cyclonedx (`cargo cyclonedx`)

## ScriptCollection cached tools

The Dockerfile runs `scdownloadcacheabletools`.
This installs additional cacheable tools provided by ScriptCollection. The exact set depends on the ScriptCollection implementation/version.
See [according documentation in ScriptCollection](https://github.com/anionDevelopment/ScriptCollection/blob/main/ScriptCollection/Other/Reference/ReferenceContent/Articles/DownloadableTools.md).

## Additional language tooling

The image also includes:

- Flutter SDK and Dart CLI tooling
- Go toolchain
