from platform_android.utils.android_strategies import (
    ARCH_TRIPLE_MAP,
    get_host_subpath,
    ARCH_FLAGS_STRATEGY
)

def configure(env: "SConsEnvironment"):
    # 1. Validation and Infrastructure Guard Layers
    supported_arches = ["x86_32", "x86_64", "arm32", "arm64"]
    validate_arch(env["arch"], get_name(), supported_arches)

    min_api = get_min_target_api()
    if get_min_sdk_version(env["ndk_platform"]) < min_api:
        print_warning(f"Minimum supported Android target api is {min_api}. Forcing target api {min_api}.")
        env["ndk_platform"] = f"android-{min_api}"

    install_ndk_if_needed(env)
    ndk_root = env["ANDROID_NDK_ROOT"]

    # 2. Linear Architecture Target Definition (O(1) Lookup)
    target_triple = ARCH_TRIPLE_MAP.get(env["arch"], "aarch64-linux-android")
    target_option = ["-target", f"{target_triple}{get_min_sdk_version(env['ndk_platform'])}"]

    env.Append(ASFLAGS=[target_option, "-c"])
    env.Append(CCFLAGS=target_option)
    env.Append(LINKFLAGS=target_option)

    # 3. Optimization and LTO Configuration
    if env["lto"] == "auto":
        env["lto"] = "none"

    if env["lto"] != "none":
        lto_flag = "-flto=thin" if env["lto"] == "thin" else "-flto"
        env.Append(CCFLAGS=[lto_flag])
        env.Append(LINKFLAGS=[lto_flag])

    # 4. Toolchain and Compiler Path Resolution
    env["SHLIBSUFFIX"] = ".so"
    if env["PLATFORM"] == "win32":
        env.use_windows_spawn_fix()

    host_subpath = get_host_subpath(sys.platform, platform.machine())
    compiler_path = os.path.join(ndk_root, "toolchains", "llvm", "prebuilt", host_subpath, "bin")

    env["CC"] = os.path.join(compiler_path, "clang")
    env["CXX"] = os.path.join(compiler_path, "clang++")
    env["AR"] = os.path.join(compiler_path, "llvm-ar")
    env["RANLIB"] = os.path.join(compiler_path, "llvm-ranlib")
    env["AS"] = os.path.join(compiler_path, "clang")

    env.Append(
        CCFLAGS=["-fpic", "-ffunction-sections", "-funwind-tables", "-fstack-protector-strong", "-fvisibility=hidden"])

    # 5. Dependency Scanning (Perfetto & Swappy Validation)
    if should_enable_perfetto(env) and detect_perfetto():
        env["profiler"] = "perfetto"
        env["profiler_path"] = os.path.abspath("thirdparty/perfetto")

    has_swappy = detect_swappy()
    if not has_swappy and env["swappy"]:
        print_error("Use build option `swappy=no` to ignore missing Swappy dependency and build without it.")
        sys.exit(255)

    if get_min_sdk_version(env["ndk_platform"]) >= 24:
        env.Append(CPPDEFINES=[("_FILE_OFFSET_BITS", 64)])

    # 6. Execution of Architecture Flags via Strategy Pattern (O(1))
    architecture_strategy = ARCH_FLAGS_STRATEGY.get(env["arch"])
    if architecture_strategy:
        architecture_strategy(env, has_swappy)

    env.Append(CCFLAGS=["-ffp-contract=off"])

    # 7. Global Linker Flags and Graphics API Core Bindings
    env.Append(LINKFLAGS=["-Wl,--gc-sections", "-Wl,--no-undefined", "-Wl,-z,now", "-Wl,--build-id",
                          "-Wl,-soname,libgodot_android.so"])
    env.Prepend(CPPPATH=["#platform/android"])
    env.Append(CPPDEFINES=["ANDROID_ENABLED", "UNIX_ENABLED"])
    env.Append(LIBS=["OpenSLES", "EGL", "android", "log", "z", "dl"])

    if env["vulkan"]:
        env.Append(CPPDEFINES=["VULKAN_ENABLED", "RD_ENABLED"])
        if has_swappy:
            env.Append(CPPDEFINES=["SWAPPY_FRAME_PACING_ENABLED"])
            env.Append(LIBS=["swappy_static"])
        if not env["use_volk"]:
            env.Append(LIBS=["vulkan"])

    if env["opengl3"]:
        env.Append(CPPDEFINES=["GLES3_ENABLED"])
        env.Append(LIBS=["GLESv3"])
