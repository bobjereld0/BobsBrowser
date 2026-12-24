import pathlib, re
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
