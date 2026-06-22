import platform
import subprocess
import os

def get_windows_version():
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
        try:
            major = winreg.QueryValueEx(key, "CurrentMajorVersionNumber")[0]
            minor = winreg.QueryValueEx(key, "CurrentMinorVersionNumber")[0]
            build = winreg.QueryValueEx(key, "CurrentBuildNumber")[0]
            display = winreg.QueryValueEx(key, "DisplayVersion")[0]
            release = winreg.QueryValueEx(key, "ReleaseId")[0]
            return {
                "major": major,
                "minor": minor,
                "build": build,
                "display_version": display,
                "release_id": release,
                "is_win11": major >= 10 and build >= "22000",
                "pretty": f"Windows {major}.{minor} (Build {build}, {display})"
            }
        finally:
            winreg.CloseKey(key)
    except:
        return {
            "major": 0,
            "build": "0",
            "is_win11": False,
            "pretty": platform.version()
        }

def get_system_info():
    info = {"os": get_windows_version()}
    info["hostname"] = platform.node()
    try:
        import psutil
        info["ram_gb"] = round(psutil.virtual_memory().total / (1024**3), 1)
        info["ram_used_pct"] = psutil.virtual_memory().percent
        info["cpu_pct"] = psutil.cpu_percent(interval=0.5)
        info["disk_gb"] = round(psutil.disk_usage("/").total / (1024**3), 1)
        info["disk_free_gb"] = round(psutil.disk_usage("/").free / (1024**3), 1)
    except ImportError:
        pass
    return info

def check_antivirus():
    try:
        result = subprocess.run(
            ["powershell", "-Command", "Get-MpComputerStatus | Select-Object -Property RealTimeProtectionEnabled"],
            capture_output=True, text=True, timeout=10
        )
        return "RealTimeProtectionEnabled : True" in result.stdout
    except:
        return None

def run_diagnostic():
    info = get_system_info()
    lines = [f"Sistema: {info['os']['pretty']}"]
    lines.append(f"Host: {info.get('hostname', 'N/A')}")
    if "ram_gb" in info:
        lines.append(f"RAM: {info['ram_gb']} GB ({info['ram_used_pct']}% em uso)")
    if "cpu_pct" in info:
        lines.append(f"CPU: {info['cpu_pct']}%")
    if "disk_gb" in info:
        lines.append(f"Disco: {info['disk_gb']} GB total, {info['disk_free_gb']} GB livres")
    av = check_antivirus()
    if av is not None:
        lines.append(f"Antivirus: {'Ativo' if av else 'Desativado'}")
    return "\n".join(lines)
