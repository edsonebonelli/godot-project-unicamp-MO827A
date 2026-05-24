#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Specialist strategies and lookup tables to eliminate nested conditional trees
within the Android platform configuration module.
"""
# Strategy Lookup 1: Resolves target triples based on selected architecture
ARCH_TRIPLE_MAP = {
    "arm32": "armv7a-linux-androideabi",
    "arm64": "aarch64-linux-android",
    "x86_32": "i686-linux-android",
    "x86_64": "x86_64-linux-android"
}

# Strategy Lookup 2: Resolves NDK host subpaths based on development OS host
def get_host_subpath(sys_platform: str, machine_arch: str) -> str:
    if sys_platform.startswith("linux"):
        return "linux-x86_64"
    if sys_platform.startswith("darwin"):
        return "darwin-x86_64"
    if sys_platform.startswith("win"):
        return "windows-x86_64" if machine_arch.endswith("64") else "windows"
    return "linux-x86_64"  # Fallback default

# Strategy Lookup 3: Architecture-specific compiler compiler flags configuration
def apply_x86_32_flags(env, has_swappy):
    if has_swappy:
        env.Append(LIBPATH=["#thirdparty/swappy-frame-pacing/x86"])

def apply_x86_64_flags(env, has_swappy):
    if has_swappy:
        env.Append(LIBPATH=["#thirdparty/swappy-frame-pacing/x86_64"])

def apply_arm32_flags(env, has_swappy):
    env.Append(CCFLAGS=["-march=armv7-a", "-mfloat-abi=softfp"])
    env.Append(CPPDEFINES=["__ARM_ARCH_7__", "__ARM_ARCH_7A__", "__ARM_NEON__"])
    if has_swappy:
        env.Append(LIBPATH=["#thirdparty/swappy-frame-pacing/armeabi-v7a"])

def apply_arm64_flags(env, has_swappy):
    env.Append(CCFLAGS=["-mfix-cortex-a53-835769"])
    env.Append(CPPDEFINES=["__ARM_ARCH_8A__"])
    if has_swappy:
        env.Append(LIBPATH=["#thirdparty/swappy-frame-pacing/arm64-v8a"])

ARCH_FLAGS_STRATEGY = {
    "x86_32": apply_x86_32_flags,
    "x86_64": apply_x86_64_flags,
    "arm32": apply_arm32_flags,
    "arm64": apply_arm64_flags
}
