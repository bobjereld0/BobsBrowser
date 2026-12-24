/* -*- Mode: Java; c-basic-offset: 4; tab-width: 4; indent-tabs-mode: nil; -*-
 * This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

package com.igalia.wolvic.ui.widgets.settings;

import android.content.Context;
import android.net.Uri;
import android.view.LayoutInflater;

import androidx.annotation.NonNull;
import androidx.databinding.DataBindingUtil;

import com.igalia.wolvic.R;
import com.igalia.wolvic.VRBrowserApplication;
import com.igalia.wolvic.browser.SettingsStore;
import com.igalia.wolvic.databinding.OptionsEnvironmentBinding;
import com.igalia.wolvic.ui.widgets.UIWidget;
import com.igalia.wolvic.ui.widgets.WidgetManagerDelegate;
import com.igalia.wolvic.ui.widgets.WidgetPlacement;
import com.igalia.wolvic.ui.widgets.WindowWidget;
import com.igalia.wolvic.ui.widgets.prompts.FilePromptWidget;
import com.igalia.wolvic.utils.PanoramaEnvironment;

class EnvironmentOptionsView extends SettingsView {

    public EnvironmentOptionsView(Context aContext, WidgetManagerDelegate aWidgetManager) {
        super(aContext, aWidgetManager);
        updateUI();
    }

    @Override
    protected void updateUI() {
        super.updateUI();

        OptionsEnvironmentBinding binding = DataBindingUtil.inflate(
                LayoutInflater.from(getContext()), R.layout.options_environment, this, true);
        binding.headerLayout.setBackClickListener(view -> onDismiss());
        binding.choosePanorama.setOnClickListener(view -> choosePanorama());
        binding.removePanorama.setOnClickListener(view -> {
            Context context = getContext();
            PanoramaEnvironment.removeAllExcept(context, null);
            apply(context, mWidgetManager, SettingsStore.ENV_DEFAULT, true);
            exitWholeSettings();
        });
    }

    @Override
    public void onShown() {
        super.onShown();
        mWidgetManager.pushWorldBrightness(this, WidgetManagerDelegate.DEFAULT_NO_DIM_BRIGHTNESS);
    }

    @Override
    public void onHidden() {
        mWidgetManager.popWorldBrightness(this);
    }

    private void choosePanorama() {
        final Context context = getContext();
        final WidgetManagerDelegate widgets = mWidgetManager;
        final WindowWidget window = widgets.getFocusedWindow();
        exitWholeSettings();

        FilePromptWidget prompt = new FilePromptWidget(context);
        prompt.setMimeTypes(new String[]{"image/*"});
        prompt.setTitle(context.getString(R.string.panorama_picker_title));
        prompt.setMessage(context.getString(R.string.panorama_picker_message));
        prompt.setPromptDelegate(new FilePromptWidget.FilePromptDelegate() {
            @Override
            public void confirm(@NonNull Uri[] uris) {
                load(context, widgets, window, uris[0]);
            }

            @Override
            public void dismiss() {
            }
        });
        prompt.getPlacement().parentHandle = window.getHandle();
        prompt.getPlacement().parentAnchorY = 0.0f;
        prompt.getPlacement().translationY =
                WidgetPlacement.unitFromMeters(context, R.dimen.js_prompt_y_distance);
        prompt.show(UIWidget.REQUEST_FOCUS, true);
    }

    private static void load(Context context, WidgetManagerDelegate widgets, WindowWidget window, Uri uri) {
        VRBrowserApplication application = (VRBrowserApplication) context.getApplicationContext();
        application.getExecutors().backgroundThread().post(() -> {
            try {
                String envId = PanoramaEnvironment.create(context, uri);
                application.getExecutors().mainThread().execute(() -> apply(context, widgets, envId, false));
            } catch (Exception | OutOfMemoryError e) {
                e.printStackTrace();
                application.getExecutors().mainThread().execute(() -> window.showAlert(
                        context.getString(R.string.panorama_error_title),
                        context.getString(R.string.panorama_error_message),
                        null));
            }
        });
    }

    private static void apply(Context context, WidgetManagerDelegate widgets, String envId, boolean passthrough) {
        SettingsStore settings = SettingsStore.getInstance(context);
        settings.setEnvironment(envId);
        settings.setStartWithPassthroughEnabled(passthrough);
        if (widgets.isPassthroughEnabled() != passthrough) {
            widgets.togglePassthrough();
        }
        if (!passthrough) {
            widgets.updateEnvironment();
        }
    }

    @Override
    protected SettingViewType getType() {
        return SettingViewType.ENVIRONMENT;
    }
}
