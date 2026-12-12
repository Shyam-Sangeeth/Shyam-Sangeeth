<div align="center">

<a href="#"><img src="projects-carousel.svg" width="100%" alt="Shyam Sangeeth, full stack developer, with his projects; then a slide for each project (AudioDesk, CastDesk, Headroom, Knob Hub, Knob Hub Apps, SensorPanel, Leftovers, OmniOS and Netflix 5.1 Surround) with an animated diagram of how it works"/></a>

<p align="center">
<a href="https://github.com/Shyam-Sangeeth/AudioDesk"><img src="tiles/audiodesk.svg" width="190" alt="AudioDesk" title="AudioDesk"></a> <a href="https://github.com/Shyam-Sangeeth/CastDesk"><img src="tiles/castdesk.svg" width="190" alt="CastDesk" title="CastDesk"></a> <a href="https://github.com/Shyam-Sangeeth/Headroom"><img src="tiles/headroom.svg" width="190" alt="Headroom" title="Headroom"></a><br>
<a href="https://github.com/Shyam-Sangeeth/KnobHub"><img src="tiles/knobhub.svg" width="190" alt="Knob Hub" title="Knob Hub"></a> <a href="https://github.com/Shyam-Sangeeth/KnobHub-Apps"><img src="tiles/knobhub-apps.svg" width="190" alt="Knob Hub Apps" title="Knob Hub Apps"></a> <a href="https://github.com/Shyam-Sangeeth/SensorPanel"><img src="tiles/sensorpanel.svg" width="190" alt="SensorPanel" title="SensorPanel"></a><br>
<a href="https://github.com/Shyam-Sangeeth/Leftovers"><img src="tiles/leftovers.svg" width="190" alt="Leftovers" title="Leftovers"></a> <a href="https://github.com/Shyam-Sangeeth/OmniOS"><img src="tiles/omnios.svg" width="190" alt="OmniOS" title="OmniOS"></a> <a href="https://github.com/Shyam-Sangeeth/Edge_5.1_Audio_Netflix"><img src="tiles/netflix-51.svg" width="190" alt="Netflix 5.1 Surround for Edge" title="Netflix 5.1 Surround for Edge"></a>
</p>

</div>

Full stack developer with 5+ years of production web applications in Node.js, TypeScript, React and Python. Outside work I build Windows apps, hardware and an operating system.

## Projects

**[AudioDesk](https://github.com/Shyam-Sangeeth/AudioDesk)** · C#, WPF, Windows &nbsp;<a href="https://github.com/Shyam-Sangeeth/AudioDesk/releases/latest"><img src="badges/audiodesk.svg" height="20" align="top" alt="Stars and latest release"></a><br>
A helper for SteelSeries Sonar. For each channel (Game, Media, Aux) you choose whether apps go through Sonar for its EQ and effects, or bypass it and play lossless on your real device at its full sample rate, bit depth and channel count. It also adds profiles, presets per device and more control over Sonar.

**[CastDesk](https://github.com/Shyam-Sangeeth/CastDesk)** · C#, WinForms, WebView2 &nbsp;<a href="https://github.com/Shyam-Sangeeth/CastDesk/releases/latest"><img src="badges/castdesk.svg" height="20" align="top" alt="Stars and latest release"></a><br>
Cast YouTube from your phone to your Windows PC. The phone's YouTube app finds the PC in its Cast menu like a smart TV (CastDesk answers its SSDP and DIAL discovery), and the video plays in YouTube's own TV app, so quality up to 4K, sign-in and the phone's controls all work. It runs in the tray, and updates itself from GitHub releases.

**[Headroom](https://github.com/Shyam-Sangeeth/Headroom)** · TypeScript, VS Code extension &nbsp;<a href="https://github.com/Shyam-Sangeeth/Headroom/releases/latest"><img src="badges/headroom.svg" height="20" align="top" alt="Stars and latest release"></a><br>
A VS Code extension for Claude Code. It shows how much of your plan's 5-hour and weekly limits is left and how long it lasts at your pace, where your tokens go and what they'd cost on the API, and when each chat's cache expires and how full its context window is. It tracks sessions that a usage limit stopped and can continue them by itself once the limit resets, even when it resets early, in the VS Code panel as well as the terminal. If you have several Claude accounts, it shows them side by side and switches Claude Code between them.

**[Knob Hub](https://github.com/Shyam-Sangeeth/KnobHub)** · C (LVGL), C#, ESP32-S3 &nbsp;<a href="https://github.com/Shyam-Sangeeth/KnobHub/releases/latest"><img src="badges/knobhub.svg" height="20" align="top" alt="Stars and latest release"></a><br>
A turnable, touchable PC controller built on the Elecrow CrowPanel 1.28" round knob display. Its firmware, Knob OS, only draws screens; the apps run on the PC as Knob Hub plugins, so a new app needs no firmware update. Apps so far: AudioDesk, Media, Counter, Displays, Timer and Screen.

**[Knob Hub Apps](https://github.com/Shyam-Sangeeth/KnobHub-Apps)** · C#, Knob Hub plugins &nbsp;<a href="https://github.com/Shyam-Sangeeth/KnobHub-Apps/releases"><img src="badges/knobhub-apps.svg" height="20" align="top" alt="Stars and latest release"></a><br>
Apps for Knob Hub, currently AudioDesk, Counter, Displays, Timer and Screen. Each one runs on the PC inside Knob Hub and shows its screens on the knob. They're released as `.knobapp` files that Knob Hub's **Add apps** window installs and updates.

**[SensorPanel](https://github.com/Shyam-Sangeeth/SensorPanel)** · C#, Windows &nbsp;<a href="https://github.com/Shyam-Sangeeth/SensorPanel/releases/latest"><img src="badges/sensorpanel.svg" height="20" align="top" alt="Stars and latest release"></a><br>
Live hardware sensor panels for small screens: CPU, GPU, memory, drive, fan and framerate readings on a 3.5" USB display or an HDMI screen, with an editor to design the panel.

**[Leftovers](https://github.com/Shyam-Sangeeth/Leftovers)** · C#, WPF, Windows &nbsp;<a href="https://github.com/Shyam-Sangeeth/Leftovers/releases/latest"><img src="badges/leftovers.svg" height="20" align="top" alt="Stars and latest release"></a><br>
Finds the folders that uninstalled apps leave behind in AppData, ProgramData and Program Files. For each folder it checks whether anything still uses it: installed programs, Store apps, running programs, services, startup entries, shortcuts, PATH and VS Code extensions. It sorts them into groups, from left by uninstalled apps to changed lately, game saves and caches. It never suggests game saves or anything it can't be sure of, and it moves only the folders you tick to the Recycle Bin.

**[OmniOS](https://github.com/Shyam-Sangeeth/OmniOS)** · C++20, Qt 6 / QML, Arch Linux &nbsp;<a href="https://github.com/Shyam-Sangeeth/OmniOS/stargazers"><img src="badges/omnios.svg" height="20" align="top" alt="Stars and latest release"></a><br>
A gaming operating system built on Arch Linux. It boots from USB into a KDE Plasma desktop with a controller-friendly **Game Mode**, a PS5-style tile launcher that builds your library from `~/Games` and Steam. It runs Linux games natively, Windows games through Steam and Proton, and console games through emulators. It includes its own installer, and the ISO builds in Docker and is tested in QEMU.

**[Netflix 5.1 Surround for Edge](https://github.com/Shyam-Sangeeth/Edge_5.1_Audio_Netflix)** · JavaScript, browser extension &nbsp;<a href="https://github.com/Shyam-Sangeeth/Edge_5.1_Audio_Netflix/releases/latest"><img src="badges/netflix-51.svg" height="20" align="top" alt="Stars and latest release"></a><br>
A Microsoft Edge extension that turns on 5.1 surround audio on Netflix, which normally plays in stereo on desktop, in both the Edge browser and the Windows Netflix app.

## GitHub stats

<p align="center">
<a href="https://github.com/Shyam-Sangeeth?tab=repositories"><img src="cards/figures.svg" width="61%" alt="GitHub figures: repositories, releases, commits and contributions, streaks, issues and pull requests"></a> <a href="https://github.com/Shyam-Sangeeth?tab=repositories"><img src="cards/languages.svg" width="37%" alt="Languages across my projects"></a>
</p>
<p align="center">
<a href="#"><img src="cards/activity.svg" width="99%" alt="Contributions per week over the last 12 months"></a>
</p>

## Tech stack

<table>
<tr><td>Languages</td><td><a href="#"><img src="icons/javascript.svg" width="40" height="40" alt="JavaScript" title="JavaScript"></a> <a href="#"><img src="icons/typescript.svg" width="40" height="40" alt="TypeScript" title="TypeScript"></a> <a href="#"><img src="icons/python.svg" width="40" height="40" alt="Python" title="Python"></a> <a href="#"><img src="icons/csharp.svg" width="40" height="40" alt="C#" title="C#"></a> <a href="#"><img src="icons/cpp.svg" width="40" height="40" alt="C++" title="C++"></a> <a href="#"><img src="icons/c.svg" width="40" height="40" alt="C" title="C"></a> <a href="#"><img src="icons/java.svg" width="40" height="40" alt="Java" title="Java"></a> <a href="#"><img src="icons/powershell.svg" width="40" height="40" alt="PowerShell" title="PowerShell"></a> <a href="#"><img src="icons/bash.svg" width="40" height="40" alt="Bash" title="Bash"></a></td></tr>
<tr><td>Web</td><td><a href="#"><img src="icons/html.svg" width="40" height="40" alt="HTML" title="HTML"></a> <a href="#"><img src="icons/css.svg" width="40" height="40" alt="CSS" title="CSS"></a> <a href="#"><img src="icons/nodejs.svg" width="40" height="40" alt="Node.js" title="Node.js"></a> <a href="#"><img src="icons/express.svg" width="40" height="40" alt="Express" title="Express"></a> <a href="#"><img src="icons/react.svg" width="40" height="40" alt="React" title="React"></a> <a href="#"><img src="icons/antdesign.svg" width="40" height="40" alt="Ant Design" title="Ant Design"></a> <a href="#"><img src="icons/bootstrap.svg" width="40" height="40" alt="Bootstrap" title="Bootstrap"></a> <a href="#"><img src="icons/flask.svg" width="40" height="40" alt="Flask" title="Flask"></a> <a href="#"><img src="icons/jest.svg" width="40" height="40" alt="Jest" title="Jest"></a> <a href="#"><img src="icons/postman.svg" width="40" height="40" alt="Postman" title="Postman"></a></td></tr>
<tr><td>Desktop</td><td><a href="#"><img src="icons/dotnet.svg" width="40" height="40" alt=".NET" title=".NET"></a> <a href="#"><img src="icons/qt.svg" width="40" height="40" alt="Qt" title="Qt"></a> <a href="#"><img src="icons/vscode.svg" width="40" height="40" alt="VS Code extension API" title="VS Code extension API"></a> <a href="#"><img src="icons/visualstudio.svg" width="40" height="40" alt="Visual Studio" title="Visual Studio"></a> <a href="#"><img src="icons/vim.svg" width="40" height="40" alt="Vim" title="Vim"></a> <a href="#"><img src="icons/cmake.svg" width="40" height="40" alt="CMake" title="CMake"></a></td></tr>
<tr><td>Data</td><td><a href="#"><img src="icons/mysql.svg" width="40" height="40" alt="MySQL" title="MySQL"></a> <a href="#"><img src="icons/mongodb.svg" width="40" height="40" alt="MongoDB" title="MongoDB"></a> <a href="#"><img src="icons/redis.svg" width="40" height="40" alt="Redis" title="Redis"></a> <a href="#"><img src="icons/sqlalchemy.svg" width="40" height="40" alt="SQLAlchemy" title="SQLAlchemy"></a> <a href="#"><img src="icons/sequelize.svg" width="40" height="40" alt="Sequelize" title="Sequelize"></a></td></tr>
<tr><td>Messaging and auth</td><td><a href="#"><img src="icons/kafka.svg" width="40" height="40" alt="Kafka" title="Kafka"></a> <a href="#"><img src="icons/bullmq.svg" width="40" height="40" alt="BullMQ" title="BullMQ"></a> <a href="#"><img src="icons/mqtt.svg" width="40" height="40" alt="MQTT" title="MQTT"></a> <a href="#"><img src="icons/keycloak.svg" width="40" height="40" alt="Keycloak" title="Keycloak"></a></td></tr>
<tr><td>DevOps</td><td><a href="#"><img src="icons/docker.svg" width="40" height="40" alt="Docker" title="Docker"></a> <a href="#"><img src="icons/dockercompose.svg" width="40" height="40" alt="Docker Compose" title="Docker Compose"></a> <a href="#"><img src="icons/podman.svg" width="40" height="40" alt="Podman" title="Podman"></a> <a href="#"><img src="icons/qemu.svg" width="40" height="40" alt="QEMU" title="QEMU"></a> <a href="#"><img src="icons/kubernetes.svg" width="40" height="40" alt="Kubernetes" title="Kubernetes"></a> <a href="#"><img src="icons/nginx.svg" width="40" height="40" alt="Nginx" title="Nginx"></a> <a href="#"><img src="icons/jenkins.svg" width="40" height="40" alt="Jenkins" title="Jenkins"></a> <a href="#"><img src="icons/githubactions.svg" width="40" height="40" alt="GitHub Actions" title="GitHub Actions"></a> <a href="#"><img src="icons/git.svg" width="40" height="40" alt="Git" title="Git"></a></td></tr>
<tr><td>Embedded and IoT</td><td><a href="#"><img src="icons/arduino.svg" width="40" height="40" alt="Arduino" title="Arduino"></a> <a href="#"><img src="icons/raspberrypi.svg" width="40" height="40" alt="Raspberry Pi" title="Raspberry Pi"></a> <a href="#"><img src="icons/espressif.svg" width="40" height="40" alt="ESP32" title="ESP32"></a> <a href="#"><img src="icons/platformio.svg" width="40" height="40" alt="PlatformIO" title="PlatformIO"></a> <a href="#"><img src="icons/lvgl.svg" width="40" height="40" alt="LVGL" title="LVGL"></a> <a href="#"><img src="icons/homeassistant.svg" width="40" height="40" alt="Home Assistant" title="Home Assistant"></a></td></tr>
<tr><td>Platforms</td><td><a href="#"><img src="icons/windows.svg" width="40" height="40" alt="Windows" title="Windows"></a> <a href="#"><img src="icons/macos.svg" width="40" height="40" alt="macOS" title="macOS"></a> <a href="#"><img src="icons/linux.svg" width="40" height="40" alt="Linux" title="Linux"></a> <a href="#"><img src="icons/archlinux.svg" width="40" height="40" alt="Arch Linux" title="Arch Linux"></a> <a href="#"><img src="icons/kdeplasma.svg" width="40" height="40" alt="KDE Plasma" title="KDE Plasma"></a></td></tr>
</table>

## 🌱 Outside work

- 👀 Interested in PC audio, IoT, game development and OS development
- 🎮 Currently building Knob Hub and OmniOS
