# -*- coding: utf-8 -*-
"""
jinja2 rezbuild.py - pip install with rez variants
"""
import os
import sys
import shutil
import subprocess


def run_cmd(cmd, cwd=None):
    """명령 실행"""
    print(f"[RUN] {cmd}  (cwd={cwd})")
    subprocess.run(
        ["bash", "-lc", cmd],
        cwd=cwd,
        check=True,
    )


def clean_install_dir(path):
    """설치 디렉토리 제거"""
    if os.path.isdir(path):
        print(f"Removing install directory: {path}")
        shutil.rmtree(path)


def build(source_path, build_path, install_path, targets):
    name = os.environ.get("REZ_BUILD_PROJECT_NAME", "jinja2")
    version = os.environ.get("REZ_BUILD_PROJECT_VERSION")
    if not version:
        sys.exit("REZ_BUILD_PROJECT_VERSION not set")

    # Python 버전 (rez variant가 제공)
    py_major = os.environ.get("REZ_PYTHON_MAJOR_VERSION", "3")
    py_minor = os.environ.get("REZ_PYTHON_MINOR_VERSION", "13")
    py_version = f"{py_major}.{py_minor}"
    print(f"Building jinja2 for Python {py_version}")

    # Python executable
    python_root = os.environ.get("REZ_PYTHON_ROOT", "")
    python_exe = os.path.join(python_root, "bin", f"python{py_version}") if python_root else ""
    if not python_exe or not os.path.exists(python_exe):
        python_exe = os.path.join(python_root, "bin", "python3") if python_root else ""
    if not python_exe or not os.path.exists(python_exe):
        python_exe = shutil.which("python3") or sys.executable
        print(f"Warning: Rez Python not found, using: {python_exe}")
    else:
        print(f"Using Python: {python_exe}")

    # variant subpath
    variant_subpath = os.environ.get("REZ_BUILD_VARIANT_SUBPATH", "")

    # 설치 경로
    install_root = install_path
    if "install" in targets:
        install_root = f"/core/Linux/APPZ/packages/{name}/{version}/{variant_subpath}"
        clean_install_dir(install_root)

    # pip install target
    site_packages = os.path.join(install_root, "lib", f"python{py_version}", "site-packages")
    os.makedirs(site_packages, exist_ok=True)

    # pip install jinja2 + markupsafe
    run_cmd(f"{python_exe} -m pip install jinja2=={version} --no-deps --upgrade --target {site_packages}")
    run_cmd(f"{python_exe} -m pip install markupsafe==2.1.3 --no-deps --upgrade --target {site_packages}")

    if "install" in targets:
        # package.py 복사 (버전 루트에 1개)
        server_base = f"/core/Linux/APPZ/packages/{name}/{version}"
        os.makedirs(server_base, exist_ok=True)
        dst_pkg = os.path.join(server_base, "package.py")
        print(f"Copying package.py -> {dst_pkg}")
        shutil.copy(os.path.join(source_path, "package.py"), dst_pkg)

        # 빌드 마커
        marker = os.path.join(build_path, "build.rxt")
        open(marker, "a").close()

    print(f"jinja2-{version} (Python {py_version}) install complete: {install_root}")


if __name__ == "__main__":
    build(
        source_path=os.environ["REZ_BUILD_SOURCE_PATH"],
        build_path=os.environ["REZ_BUILD_PATH"],
        install_path=os.environ["REZ_BUILD_INSTALL_PATH"],
        targets=sys.argv[1:],
    )
