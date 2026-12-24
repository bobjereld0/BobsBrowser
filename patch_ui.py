import pathlib, re
ICONS = ['ic_icon_media_seek_backward_10', 'ic_icon_media_play', 'ic_icon_media_seek_forward_30']
PAUSE = 'ic_icon_media_pause'
root = pathlib.Path("wolvic/app/src")
def sub(path, pat, new, n=1, flags=re.S):
    p = root / path
    text, c = re.subn(pat, new, p.read_text(), flags=flags)
    if c < 1 or (n and c != n):
        raise SystemExit(f"{path}: {c} matches for {pat!r}")
    p.write_text(text)
W = "common/shared/com/igalia/wolvic/ui/widgets/"

# Top bar: the tray, moved above the window, with URL-bar button backgrounds.
x = "main/res/layout/tray.xml"
for f in [x, "main/res/values/styles.xml"]:
    sub(f, r"@drawable/tray_background_un[ck]\w+", "@drawable/main_button", 0)
    sub(f, r"@drawable/tray_background_(start|middle|end)_private", "@drawable/main_button_private", 0)
    sub(f, r"@drawable/tray_background_(checked|ckecked)_\w+", "@drawable/main_button_accented", 0)
sub(x, r'(<com\.igalia\.wolvic\.ui\.views\.UIButton\s+android:id="@\+id/settingsButton")',
    '<com.igalia.wolvic.ui.views.UIButton\n                android:id="@+id/extensionsButton"\n                style="@style/trayButtonMiddleTheme"\n                android:tooltipText="Extensions"\n                app:tooltipDensity="@dimen/tray_tooltip_density"\n                app:tooltipPosition="bottom"\n                app:tooltipLayout="@layout/tooltip_tray"\n                android:src="@drawable/ic_icon_addons" />\n\n            \\1')
t = W + "TrayWidget.java"
sub(t, r"( *)(mBinding\.downloadsButton\.setOnHoverListener)",
    r"\1mBinding.extensionsButton.setOnHoverListener(mButtonScaleHoverListener);\n\1mBinding.extensionsButton.setOnClickListener(view -> {\n\1    if (mAttachedWindow != null) {\n\1        mAttachedWindow.showLibrary(Windows.ContentType.ADDONS);\n\1    }\n\1});\n\n\1\2")
sub(t, r"aPlacement\.translationY = [^;]*?window_world_y\);", "aPlacement.translationY = WidgetPlacement.dpDimension(context, R.dimen.top_bar_height) + 40;")
sub(t, r"aPlacement\.anchorY = 0\.5f;", "aPlacement.anchorY = 0.0f;")
sub(t, r"aPlacement\.parentAnchorY = 0\.0f;", "aPlacement.parentAnchorY = 1.0f;")
sub(t, r"Math\.toRadians\(-45\)", "Math.toRadians(0)")
d = "main/res/values/dimen.xml"
sub(d, r'(name="tray_width">)[^<]*', r"\g<1>284dp")
sub(d, r'(name="tray_world_width"[^>]*>)[^<]*', r"\g<1>0.93")

# Resize buttons slide in under the URL bar instead of replacing it (fullscreen is unchanged).
n = W + "NavigationBarWidget.java"
sub(n, r"AnimationHelper\.fadeOut\(mBinding\.navigationBarNavigation\.navigationBarContainer, 0, null\);(?=\s*\}\s*mWidgetManager\.pushBackHandler\(mResizeBackHandler\))",
    """android.view.View sizes = mBinding.navigationBarMenu.resizeModeContainer;
            ((android.widget.FrameLayout.LayoutParams) sizes.getLayoutParams()).gravity =
                    android.view.Gravity.BOTTOM | android.view.Gravity.CENTER_HORIZONTAL;
            sizes.setTranslationY(-30);
            sizes.animate().translationY(0).setDuration(250).start();
            mWidgetPlacement.height = WidgetPlacement.dpDimension(getContext(), R.dimen.navigation_bar_height) + 64;
            mWidgetManager.updateWidget(this);""")
sub(n, r"\} else \{\s*AnimationHelper\.fadeIn\(mBinding\.navigationBarNavigation\.navigationBarContainer, AnimationHelper\.FADE_ANIMATION_DURATION, null\);\s*\}(?=\s*AnimationHelper\.fadeOut\(mBinding\.navigationBarMenu)", "}")
sub(n, r"\(\) -> onWidgetUpdate\(mAttachedWindow\)\);",
    """() -> {
            ((android.widget.FrameLayout.LayoutParams) mBinding.navigationBarMenu.resizeModeContainer.getLayoutParams()).gravity =
                    android.view.Gravity.CENTER;
            mWidgetPlacement.height = WidgetPlacement.dpDimension(getContext(), R.dimen.navigation_bar_height);
            mWidgetManager.updateWidget(this);
            onWidgetUpdate(mAttachedWindow);
        });""")

import json
# Recentre (Meta button held): wait until the new space is live, then reset the layout.
o = "openxr/cpp/DeviceDelegateOpenXR.cpp"
sub(o, r"(bool reorientRequested \{ false \};)", r"\1\n  int reorientDelay { 0 };")
sub(o, r"(m\.reorientRequested = true;)", r"\1\n        m.reorientDelay = 30;")
sub(o, r"(if \(m\.reorientRequested && m\.renderMode == device::RenderMode::StandAlone)\)", r"\1 && --m.reorientDelay <= 0)")
sub("main/cpp/BrowserWorld.cpp", r"(void BrowserWorld::OnReorient\(\) \{\n)", r"\1  m.widgetsYaw = vrb::Matrix::Identity();\n")

# Top bar laid out like the URL bar: same width, same button size, groups at both ends.
src = (root / x).read_text()
status = re.search(r'<RelativeLayout\s+android:id="@\+id/status_bar".*?</RelativeLayout>', src, re.S).group(0)
def button(i):
    b = re.search(r'<com\.igalia\.wolvic\.ui\.views\.UIButton\s+android:id="@\+id/%s".*?/>' % i, src, re.S).group(0)
    b = re.sub(r'style="[^"]*"', 'style="@style/trayButtonMiddleTheme"\n android:layout_width="@dimen/nav_button_size"\n android:layout_height="@dimen/nav_button_size"\n android:padding="@dimen/nav_button_padding"\n android:layout_marginEnd="@dimen/nav_button_margin"', b)
    return b
downloads = re.search(r'<RelativeLayout(?:(?!<RelativeLayout).)*?@\+id/downloadsButton.*?</RelativeLayout>', src, re.S).group(0)
inner = button("downloadsButton")
downloads = re.sub(r'<com\.igalia\.wolvic\.ui\.views\.UIButton\s+android:id="@\+id/downloadsButton".*?/>', lambda m: inner, downloads, flags=re.S)
opening = re.match(r"<RelativeLayout[^>]*>", status).group(0)
status = re.sub(r'\s*android:layout_(width|height|alignStart|alignEnd|marginTop|marginBottom)="[^"]*"', '', opening) + status[len(opening):]
status = status.replace('@drawable/tray_background_top', '@drawable/main_button').replace('<RelativeLayout', '<RelativeLayout\n android:layout_width="0dp"\n android:layout_weight="1"\n android:layout_height="@dimen/nav_button_size"\n android:layout_marginStart="40dp"\n android:layout_marginEnd="40dp"', 1)
head = src[:src.index("<RelativeLayout")]
parts = [button("addwindowButton"), button("tabsButton"), button("privateButton"), status, button("bookmarksButton"), downloads, button("extensionsButton"), button("settingsButton")]
(root / x).write_text(head + '<LinearLayout\n android:layout_width="match_parent"\n android:layout_height="match_parent"\n android:gravity="center_vertical"\n android:orientation="horizontal">\n' + "\n".join(parts) + '\n</LinearLayout>\n</layout>\n')
sub(d, r'(name="tray_width">)[^<]*', r"\g<1>800dp")
sub(d, r'(name="tray_height">)[^<]*', r"\g<1>64dp")
sub(d, r'(name="tray_world_width"[^>]*>)[^<]*', r"\g<1>2.4")
sub(t, r"aPlacement\.cylinder = false;", "aPlacement.cylinder = true;")

# One fullscreen bar: separate X, then back / play / forward. Only the X leaves fullscreen.
f = "main/res/layout/navigation_bar_fullscreen.xml"
def media(i, icon):
    return ('<com.igalia.wolvic.ui.views.UIButton\n android:id="@+id/%s"\n style="@style/fullScreenButtonTheme"\n android:src="@drawable/%s"\n app:privateMode="@{viewmodel.isPrivateSession}"/>\n' % (i, icon))
sub(f, r'(android:id="@\+id/fullScreenExitButton"\s+)style="[^"]*"\s+android:src="@drawable/ic_icon_back"',
    r'\1style="@style/headerBarButtonTheme"\n android:layout_marginEnd="24dp"\n android:src="@drawable/ic_icon_exit"')
sub(f, r'(<com\.igalia\.wolvic\.ui\.views\.UIButton\s+android:id="@\+id/fullScreenResizeEnterButton")',
    lambda m: media("fsBack", ICONS[0]) + media("fsPlay", ICONS[1]) + media("fsForward", ICONS[2]) + m.group(1))
sub(n, r"mFullScreenBackHandler = \(\) -> \{.*?\};\s*(?=mVRVideoBackHandler = )", "mFullScreenBackHandler = () -> {};\n        ")
sub(n, r"( *)(mBinding\.navigationBarFullscreen\.fullScreenResizeEnterButton\.setOnClickListener)",
    r"""\1mBinding.navigationBarFullscreen.fsPlay.setOnClickListener(view -> {
\1    com.igalia.wolvic.browser.Media video = fullscreenMedia();
\1    if (video != null) { if (video.isPlaying()) video.pause(); else video.play(); }
\1    updateMediaButtons();
\1});
\1mBinding.navigationBarFullscreen.fsBack.setOnClickListener(view -> seekBy(-10));
\1mBinding.navigationBarFullscreen.fsForward.setOnClickListener(view -> seekBy(30));

\1\2""")
sub(n, r"( *)(private void enterFullScreenMode\(\) \{)",
    r"""\1private com.igalia.wolvic.browser.Media fullscreenMedia() {
\1    if (getSession() == null) return null;
\1    com.igalia.wolvic.browser.Media video = getSession().getFullScreenVideo();
\1    return video != null ? video : getSession().getActiveVideo();
\1}

\1private void seekBy(double seconds) {
\1    com.igalia.wolvic.browser.Media video = fullscreenMedia();
\1    if (video != null) video.seek(Math.max(0, video.getCurrentTime() + seconds));
\1}

\1private final Runnable mMediaButtonsUpdate = this::updateMediaButtons;

\1private void updateMediaButtons() {
\1    removeCallbacks(mMediaButtonsUpdate);
\1    if (mAttachedWindow == null || !mAttachedWindow.isFullScreen()) return;
\1    com.igalia.wolvic.browser.Media video = fullscreenMedia();
\1    int visibility = video != null ? VISIBLE : GONE;
\1    mBinding.navigationBarFullscreen.fsBack.setVisibility(visibility);
\1    mBinding.navigationBarFullscreen.fsPlay.setVisibility(visibility);
\1    mBinding.navigationBarFullscreen.fsForward.setVisibility(visibility);
\1    if (video != null) mBinding.navigationBarFullscreen.fsPlay.setImageResource(video.isPlaying() ? R.drawable.PAUSE : R.drawable.PLAY);
\1    postDelayed(mMediaButtonsUpdate, 500);
\1}

\1\2
\1    postDelayed(mMediaButtonsUpdate, 300);""".replace("PAUSE", PAUSE).replace("PLAY", ICONS[1]))

# Hide each site's own player controls; drop the in-page 360 / 3D button.
h = root / "main/assets/extensions/fullscreen_helper"
mf = json.loads((h / "manifest.json").read_text())
mf["version"] = "1.3"
mf["content_scripts"][0]["js"] = ["content.js"]
(h / "manifest.json").write_text(json.dumps(mf))

# Android only reports a missing size when the app runs, so check it at build time.
import xml.dom.minidom
for name in [x, f]:
    for el in xml.dom.minidom.parse(str(root / name)).getElementsByTagName("*"):
        if el.tagName in ("layout", "data", "variable", "import", "include") or el.getAttribute("style"):
            continue
        if not (el.getAttribute("android:layout_width") and el.getAttribute("android:layout_height")):
            raise SystemExit(f"{name}: {el.tagName} {el.getAttribute('android:id')} has no size")
