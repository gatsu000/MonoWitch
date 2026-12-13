// Mono Witch layout
//   top bar  : workspaces · weather · active window | audio visualizer | tray · clock · logout
//   bottom   : floating dock — start menu (Meta key) · music · tasks · show desktop
//   desktop  : glass cards — calendar, clock · weather, media · cover
// Every screen gets the top bar and the dock; widgets go on the main screen.
// Each panel stores its screen index in "mwScreen"; apply.sh copies it to
// lastScreen while plasmashell is stopped.
var options = /* OPTIONS */ {};
var FONT = "DepartureMono Nerd Font";
var FONTSPEC = FONT + ",11,-1,5,400,0,0,0,0,0,0,0,0,0,0,1";
function cfg(w, group, kv) {
    if (!w) return;
    w.currentConfigGroup = group;
    for (var k in kv) w.writeConfig(k, kv[k]);
}

function makeTop(screen) {
    var p = new Panel;
    p.location = "top";
    p.height = 30;
    p.floating = false;
    p.opacity = "opaque";
    p.hiding = "none";
    p.currentConfigGroup = [];
    p.writeConfig("mwScreen", screen);
    p.addWidget("org.monowitch.desktop.workspaces");
    var weather = p.addWidget("org.kde.plasma.weather");
    cfg(weather, ["WeatherStation"], options.weather);
    p.addWidget("org.kde.plasma.windowlist");
    p.addWidget("org.kde.plasma.panelspacer");
    var vis = options.visualizer && p.addWidget("luisbocanegra.audio.visualizer");
    // 30 fps: half the cava + canvas repaint cost of 60 fps
    cfg(vis, ["General"], { barCount: 48, hideWhenIdle: false, framerate: 30, fillWave: false,
        barColors: "{\"enabled\": true, \"lightness\": 0.5, \"saturation\": 0.5, \"alpha\": 1, \"systemColor\": \"highlightColor\", \"systemColorSet\": \"Window\", \"custom\": \"#e8e8e8\", \"list\": [\"#e8e8e8\"], \"reverseList\": false, \"followColor\": 0, \"saturationEnabled\": false, \"lightnessEnabled\": false, \"sourceType\": 0, \"smoothGradient\": true, \"colorsOrientation\": 0, \"image\": {\"source\": \"\", \"fillMode\": 2}, \"hueStart\": 0, \"hueEnd\": 360}",
        waveFillColors: "{\"enabled\": true, \"lightness\": 0.5, \"saturation\": 0.5, \"alpha\": 0.3, \"systemColor\": \"highlightColor\", \"systemColorSet\": \"Window\", \"custom\": \"#e8e8e8\", \"list\": [\"#e8e8e8\"], \"reverseList\": false, \"followColor\": 0, \"saturationEnabled\": false, \"lightnessEnabled\": false, \"sourceType\": 0, \"smoothGradient\": true, \"colorsOrientation\": 0, \"image\": {\"source\": \"\", \"fillMode\": 2}, \"hueStart\": 0, \"hueEnd\": 360}" });
    p.addWidget("org.kde.plasma.panelspacer");
    p.addWidget("org.kde.plasma.systemtray");
    var clock = p.addWidget("org.kde.plasma.digitalclock");
    cfg(clock, ["Appearance"], {
        showDate: false, use24hFormat: 2, showSeconds: 0,
        autoFontAndSize: false, fontFamily: FONT, fontWeight: 400, fontSize: 11
    });
    p.addWidget("org.kde.plasma.lock_logout");
    return p;
}

function makeDock(screen) {
    var p = new Panel;
    p.location = "bottom";
    p.height = 46;
    p.floating = true;
    p.lengthMode = "fit";
    p.alignment = "center";
    p.opacity = "opaque";
    p.hiding = "none";
    p.currentConfigGroup = [];
    p.writeConfig("mwScreen", screen);
    // start button first, like the Windows start menu (Meta opens it too)
    var kickoff = p.addWidget("org.kde.plasma.kickoff");
    cfg(kickoff, ["General"], { icon: "monowitch-start" });
    p.addWidget("org.kde.plasma.marginsseparator");
    var music = options.music && p.addWidget("plasmusic-toolbar");
    cfg(music, ["General"], {
        maxSongWidthInPanel: 180, useCustomFont: true, customFont: FONTSPEC,
        albumCoverRadius: 0, panelBackgroundRadius: 0, colorsFromAlbumCover: false,
        fullAlbumCoverRounded: false, fullAlbumCoverRadius: 0, noMediaText: "no signal",
        // the title scroller (1px steps, see sources/pmt.plasmoid) rests while paused
        pauseTextScrollingWhileMediaIsNotPlaying: true
    });
    if (music) p.addWidget("org.kde.plasma.marginsseparator");
    var tasks = p.addWidget("org.kde.plasma.icontasks");
    cfg(tasks, ["General"], {
        launchers: options.terminal + "preferred://filemanager,preferred://browser,applications:systemsettings.desktop",
        iconSpacing: 1
    });
    p.addWidget("org.kde.plasma.marginsseparator");
    p.addWidget("org.kde.plasma.showdesktop");
}

for (var s = 0; s < screenCount; s++) {
    makeTop(s);
    makeDock(s);
}

// ---------- desktops: video wallpaper (slideshow fallback) + widgets on the main screen
var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    var desk = desktopsArray[j];
    desk.wallpaperPlugin = options.slides ? "org.kde.slideshow" : "org.kde.image";
    cfg(desk, ["Wallpaper", desk.wallpaperPlugin, "General"], options.slides ? {
        SlidePaths: options.slides, SlideInterval: 1800, FillMode: 2, SlideshowMode: 1, Image: options.wallpaper
    } : { Image: options.wallpaper, FillMode: 2 });
    // animated wallpapers (Smart Video Wallpaper Reborn): random pick every 30 min,
    // crossfade; the slideshow stays configured as fallback
    if (options.live) {  // empty when the plugin is not installed
        desk.wallpaperPlugin = "luisbocanegra.smart.video.wallpaper.reborn";
        cfg(desk, ["Wallpaper", "luisbocanegra.smart.video.wallpaper.reborn", "General"], {
            VideoUrls: options.live,
            ChangeWallpaperMode: 2, ChangeWallpaperTimerMinutes: 30, ChangeWallpaperTimerHours: 0,
            ChangeWallpaperTimerSeconds: 0, RandomMode: true, CrossfadeEnabled: true, CrossfadeDuration: 1500,
            FillMode: 2, PauseMode: 0, MuteMode: 5, Volume: 0, BlurMode: 5,
            BackgroundColor: "#000000", BatteryPausesVideo: true
        });
    }
    if (desk.screen !== 0) continue;

    // desktop file icons: columns from the right edge; widgets own the left column
    cfg(desk, ["General"], { arrangement: 1, alignment: 1 });

    // glass cards (src/plasmoids), stacked like phone widgets. Plasma
    // snaps desktop widgets to a 16 px grid, so every value is a multiple of 16.
    var geo = screenGeometry(desk.screen);
    var right = geo.width - 16, bottom = geo.height - 64;
    var card = function(name, x, y, w, h) {
        if (x + w > right || y + h > bottom) return null;
        return desk.addWidget("org.monowitch.desktop." + name, x, y, w, h);
    };
    // Keep the clock and weather together. On shorter displays move media
    // beside the calendar and omit artwork if it would overlap the dock.
    var tall = bottom >= 752;
    card("calendar", 32, 48, 448, 224);
    card("clock", 32, 288, 224, 224);
    var weatherCard = card("weather", 272, 288, 208, 224);
    cfg(weatherCard, ["General"], options.weather);
    card("media", tall ? 32 : 496, tall ? 528 : 48, 448, 224);
    card("cover", 496, tall ? 48 : 288, 320, 320);
}
