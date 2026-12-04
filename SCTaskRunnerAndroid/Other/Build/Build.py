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
        "FlutterVersion":dependency_version("Flutter"),
        "AndroidCmdlineToolsVersion":dependency_version("AndroidCmdlineTools"),
        "AndroidPlatformVersion":dependency_version("AndroidPlatform"),
        "AndroidBuildToolsVersion":dependency_version("AndroidBuildTools"),
        "AndroidNdkVersion":dependency_version("AndroidNdk"),
        "ScriptCollectionVersion":dependency_version("ScriptCollection"),
    }
    tf.build(platforms,build_arguments)


if __name__ == "__main__":
    build()
