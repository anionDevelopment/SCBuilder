import os

from ScriptCollection.GeneralUtilities import Platform
from ScriptCollection.TFCPS.Docker.TFCPS_CodeUnitSpecific_Docker import TFCPS_CodeUnitSpecific_Docker_Functions,TFCPS_CodeUnitSpecific_Docker_CLI

 
def build():
    platforms:list[Platform] = [
            Platform.Linux_AMD64,
            #Platform.Linux_ARM64,
    ]
    tf:TFCPS_CodeUnitSpecific_Docker_Functions=TFCPS_CodeUnitSpecific_Docker_CLI.parse(__file__)
    resources_folder=os.path.join(tf.get_codeunit_folder(),"Other","Resources")
    def dependency_version(dependency_name:str)->str:
        return tf.tfcps_Tools_General.get_dependency_version_in_resources_folder(resources_folder,dependency_name)
    # every selectable java-major-version (see the java-install in the Dockerfile) has its own pin
    # Other/Resources/Dependencies/JDK<major>/Version.txt which states the exact temurin-build (e.g. "25.0.4+7").
    def java_build_version(java_major_version:str)->str:
        result=dependency_version(f"JDK{java_major_version}")
        if result.split(".")[0]!=java_major_version:
            raise ValueError(f"The pin of JDK{java_major_version} states the build \"{result}\" which is not a build of java {java_major_version}.")
        return result
    # each build-arg is read from the corresponding Other/Resources/Dependencies/<dependency>/Version.txt-file
    build_arguments={
        "image_debian":tf.tfcps_Tools_General.oci_image_manager.get_registry_address_for_image_with_default_tag(tf.get_repository_folder(),"Debian"),
        "Java17BuildVersion":java_build_version("17"),
        "Java21BuildVersion":java_build_version("21"),
        "Java25BuildVersion":java_build_version("25"),
        "KotlinVersion":dependency_version("Kotlin"),
        "NodeVersion":dependency_version("Node"),
        "ChromiumVersion":dependency_version("Chromium"),
        "GoVersion":dependency_version("Go"),
        "DotNetSdkVersion":dependency_version("DotNetSdk"),
        "EpewVersion":dependency_version("Epew"),
        "GitVersionToolVersion":dependency_version("GitVersionTool"),
        "ReportGeneratorVersion":dependency_version("ReportGenerator"),
        "DocFxVersion":dependency_version("DocFx"),
        "DotNetT4Version":dependency_version("DotNetT4"),
        "CycloneDxVersion":dependency_version("CycloneDx"),
        "SwashbuckleVersion":dependency_version("Swashbuckle"),
        "RustVersion":dependency_version("Rust"),
        "CargoCycloneDxVersion":dependency_version("CargoCycloneDx"),
        "CargoLlvmCovVersion":dependency_version("CargoLlvmCov"),
        "AngularCliVersion":dependency_version("AngularCli"),
        "GoTaskVersion":dependency_version("GoTask"),
        "PnpmVersion":dependency_version("Pnpm"),
        "TypeScriptVersion":dependency_version("TypeScript"),
        "EslintVersion":dependency_version("Eslint"),
        "PrettierVersion":dependency_version("Prettier"),
        "VegaVersion":dependency_version("Vega"),
        "VegaCliVersion":dependency_version("VegaCli"),
        "VegaLiteVersion":dependency_version("VegaLite"),
        "VegaEmbedVersion":dependency_version("VegaEmbed"),
        "CycloneDxNpmVersion":dependency_version("CycloneDxNpm"),
        "PlaywrightVersion":dependency_version("Playwright"),
        "GulpCliVersion":dependency_version("GulpCli"),
        "JqVersion":dependency_version("Jq"),
        "YqVersion":dependency_version("Yq"),
        "ShellCheckVersion":dependency_version("ShellCheck"),
        "CodespellVersion":dependency_version("Codespell"),
        "GitLfsVersion":dependency_version("GitLfs"),
        "GitHubCliVersion":dependency_version("GitHubCli"),
        "GitLabCliVersion":dependency_version("GitLabCli"),
        "KubectlVersion":dependency_version("Kubectl"),
        "HelmVersion":dependency_version("Helm"),
        "KustomizeVersion":dependency_version("Kustomize"),
        "AzureCliVersion":dependency_version("AzureCli"),
        "FlutterVersion":dependency_version("Flutter"),
        "ScriptCollectionVersion":dependency_version("ScriptCollection"),
        "ClaudeCodeVersion":dependency_version("ClaudeCode"),
        "CodexVersion":dependency_version("Codex"),
        "CopilotVersion":dependency_version("Copilot"),
        "GeminiCliVersion":dependency_version("GeminiCli"),
        "CursorCliVersion":dependency_version("CursorCli"),
        "OpenSpecVersion":dependency_version("OpenSpec"),
        "OpenCodeVersion":dependency_version("OpenCode"),
        "MistralVibeVersion":dependency_version("MistralVibe"),
        "PlantUmlVersion":dependency_version("PlantUML"),
    }
    tf.build(platforms,build_arguments)
    #TODO add sboms


if __name__ == "__main__":
    build()
