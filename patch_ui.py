import pathlib, re
root = pathlib.Path("wolvic/app/src")
def sub(path, pat, new, n=1, flags=re.S):
    p = root / path
    text, c = re.subn(pat, new, p.read_text(), flags=flags)
    if c < 1 or (n and c != n):
        raise SystemExit(f"{path}: {c} matches for {pat!r}")
    p.write_text(text)

x = "main/res/layout/tray.xml"
sub(x, r'style="@style/trayButton\w*Theme"', 'style="?attr/navigationBarButtonStyle"\n                app:privateMode="@{viewmodel.isPrivateSession}"', 0)
sub(x, r'\n\s*app:privateMode="@\{viewmodel.isPrivateSession\}"(?=[^<]*?app:privateMode=)', '', 0)
sub(x, r'\n\s*app:(regularModeBackground|privateModeBackground|activeModeBackground|activeMode|clipDrawable)="[^"]*"', '', 0)
sub(x, r'android:background="@drawable/tray_background_bottom"', 'style="?attr/navigationBarStyle"')
sub(x, r'(<com\.igalia\.wolvic\.ui\.views\.UIButton\s+android:id="@\+id/settingsButton")',
    '<com.igalia.wolvic.ui.views.UIButton\n                android:id="@+id/extensionsButton"\n                style="?attr/navigationBarButtonStyle"\n                app:privateMode="@{viewmodel.isPrivateSession}"\n                android:tooltipText="Extensions"\n                app:tooltipDensity="@dimen/tray_tooltip_density"\n                app:tooltipPosition="bottom"\n                app:tooltipLayout="@layout/tooltip_tray"\n                android:src="@drawable/ic_icon_addons" />\n\n            \\1')

j = "common/shared/com/igalia/wolvic/ui/widgets/TrayWidget.java"
sub(j, r'( *)(mBinding\.downloadsButton\.setOnHoverListener)',
    r'\1mBinding.extensionsButton.setOnHoverListener(mButtonScaleHoverListener);\n\1mBinding.extensionsButton.setOnClickListener(view -> {\n\1    if (mAudio != null) {\n\1        mAudio.playSound(AudioEngine.Sound.CLICK);\n\1    }\n\1    if (mAttachedWindow != null) {\n\1        mAttachedWindow.showLibrary(Windows.ContentType.ADDONS);\n\1    }\n\1    view.requestFocusFromTouch();\n\1});\n\n\1\2')
# Sit flat above the window instead of tilted below it.
sub(j, r'aPlacement\.translationY = [^;]*?window_world_y\);', 'aPlacement.translationY = WidgetPlacement.dpDimension(context, R.dimen.top_bar_height) + 40;')
sub(j, r'aPlacement\.anchorY = 0\.5f;', 'aPlacement.anchorY = 0.0f;')
sub(j, r'aPlacement\.parentAnchorY = 0\.0f;', 'aPlacement.parentAnchorY = 1.0f;')
sub(j, r'Math\.toRadians\(-45\)', 'Math.toRadians(0)')

d = "main/res/values/dimen.xml"
sub(d, r'(name="tray_width">)[^<]*', r'\g<1>360dp')
sub(d, r'(name="tray_world_width"[^>]*>)[^<]*', r'\g<1>1.2')
sub(x, r'android:layout_width="40dp"\s+android:layout_height="40dp"', 'android:layout_width="wrap_content"\n                android:layout_height="wrap_content"')
