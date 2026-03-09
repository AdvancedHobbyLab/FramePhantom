
import sys
import subprocess
import glob
import re

def GetDeviceList():
    if sys.platform.startswith("linux"):
        found = []
        devices = glob.glob("/dev/video*")
        for device in devices:
            try:
                result = subprocess.run(
                    ["v4l2-ctl", "--device=" + device, "-D"],
                    capture_output=True,
                    text=True,
                    timeout=1
                )

                if result.stdout.count("Video Capture\n") > 1:
                    match = re.search(r"Card type\s*:\s*(.+)", result.stdout)
                    name = match.group(1) if match else None
                    found.append((name + " (" + device + ")", device))

            except subprocess.TimeoutExpired:
                print("The subprocess timed out!")
        return found

    else:
        if sys.platform.startswith("win"):
            cmd = ["ffmpeg", "-list_devices", "true", "-f", "dshow", "-i", "dummy"]
        elif sys.platform == "darwin":
            cmd = ["ffmpeg", "-f", "avfoundation", "-list_devices", "true", "-i", ""]
        else:
            return []

        proc = subprocess.run(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        devices = []

        lines = proc.stderr.splitlines()
        for line in lines:
            print(line)
            m = re.search(r'\"(.+?)\"', line)
            if m:
                name = m.group(1)
                # Map to identifier for OpenCV
                if sys.platform.startswith("linux"):
                    # After the name line, the device line is usually /dev/videoX
                    idx = lines.index(line)
                    if idx + 1 < len(lines):
                        dev_line = lines[idx + 1].strip()
                        if dev_line.startswith("/dev/video"):
                            identifier = dev_line
                        else:
                            identifier = name
                    else:
                        identifier = name
                elif sys.platform.startswith("win"):
                    # OpenCV uses 'video=<name>' for dshow
                    identifier = f"video={name}"
                elif sys.platform == "darwin":
                    # Use index in avfoundation
                    identifier = str(lines.index(line))
                else:
                    identifier = name
                devices.append((name, identifier))
    return devices