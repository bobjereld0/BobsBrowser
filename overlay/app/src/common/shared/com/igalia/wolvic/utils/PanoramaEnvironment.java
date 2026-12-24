package com.igalia.wolvic.utils;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.net.Uri;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;

/**
 * A user's own 360 degree panorama, stored as the six cube faces that the renderer loads.
 */
public class PanoramaEnvironment {
    public static final String PREFIX = "custom_";

    private static final int FACE_SIZE = 1024;
    private static final int MAX_WIDTH = 4096;
    private static final String[] FACES = {"posx", "negx", "posy", "negy", "posz", "negz"};

    private static File root(@NonNull Context context) {
        return new File(context.getFilesDir(), "panorama");
    }

    @Nullable
    public static String getPath(@NonNull Context context, @NonNull String envId) {
        File folder = new File(root(context), envId);
        return envId.startsWith(PREFIX) && folder.isDirectory() ? folder.getAbsolutePath() : null;
    }

    /** Converts an equirectangular (2:1) image and returns the new environment id. Slow. */
    @NonNull
    public static String create(@NonNull Context context, @NonNull Uri uri) throws IOException {
        Bitmap source = decode(context, uri);
        int width = source.getWidth();
        int height = source.getHeight();
        float ratio = (float) width / height;
        if (ratio < 1.9f || ratio > 2.1f) {
            source.recycle();
            throw new IOException("Not a 360 panorama");
        }
        int[] pixels = new int[width * height];
        source.getPixels(pixels, 0, width, 0, 0, width, height);
        source.recycle();

        // A new folder name each time, because the renderer skips a path it has already loaded.
        String envId = PREFIX + System.currentTimeMillis();
        File folder = new File(root(context), envId);
        if (!folder.mkdirs()) {
            throw new IOException("Could not create " + folder);
        }

        try {
            int[] face = new int[FACE_SIZE * FACE_SIZE];
            for (int f = 0; f < FACES.length; f++) {
                render(f, pixels, width, height, face);
                Bitmap bitmap = Bitmap.createBitmap(face, FACE_SIZE, FACE_SIZE, Bitmap.Config.ARGB_8888);
                try (FileOutputStream out = new FileOutputStream(new File(folder, FACES[f] + "_srgb.jpg"))) {
                    if (!bitmap.compress(Bitmap.CompressFormat.JPEG, 92, out)) {
                        throw new IOException("Could not save the panorama");
                    }
                } finally {
                    bitmap.recycle();
                }
            }
        } catch (IOException e) {
            delete(folder);
            throw e;
        }

        removeAllExcept(context, envId);
        return envId;
    }

    public static void removeAllExcept(@NonNull Context context, @Nullable String envId) {
        File[] folders = root(context).listFiles();
        if (folders == null) {
            return;
        }
        for (File folder : folders) {
            if (!folder.getName().equals(envId)) {
                delete(folder);
            }
        }
    }

    private static void delete(File folder) {
        File[] files = folder.listFiles();
        if (files != null) {
            for (File file : files) {
                file.delete();
            }
        }
        folder.delete();
    }

    private static Bitmap decode(Context context, Uri uri) throws IOException {
        BitmapFactory.Options options = new BitmapFactory.Options();
        options.inJustDecodeBounds = true;
        try (InputStream in = context.getContentResolver().openInputStream(uri)) {
            BitmapFactory.decodeStream(in, null, options);
        }
        options.inSampleSize = 1;
        while (options.outWidth / options.inSampleSize > MAX_WIDTH) {
            options.inSampleSize *= 2;
        }
        options.inJustDecodeBounds = false;
        options.inPreferredConfig = Bitmap.Config.ARGB_8888;
        try (InputStream in = context.getContentResolver().openInputStream(uri)) {
            Bitmap bitmap = BitmapFactory.decodeStream(in, null, options);
            if (bitmap == null) {
                throw new IOException("Not an image");
            }
            return bitmap;
        }
    }

    // Face directions follow the OpenGL cube map layout. -z is straight ahead (image centre).
    private static void render(int f, int[] source, int width, int height, int[] face) {
        for (int row = 0; row < FACE_SIZE; row++) {
            double t = 2.0 * (row + 0.5) / FACE_SIZE - 1.0;
            for (int column = 0; column < FACE_SIZE; column++) {
                double s = 2.0 * (column + 0.5) / FACE_SIZE - 1.0;
                double x, y, z;
                switch (f) {
                    case 0: x = 1; y = -t; z = -s; break;
                    case 1: x = -1; y = -t; z = s; break;
                    case 2: x = s; y = 1; z = t; break;
                    case 3: x = s; y = -1; z = -t; break;
                    case 4: x = s; y = -t; z = 1; break;
                    default: x = -s; y = -t; z = -1; break;
                }
                double u = 0.5 + Math.atan2(x, -z) / (2.0 * Math.PI);
                double v = Math.acos(y / Math.sqrt(x * x + y * y + z * z)) / Math.PI;
                face[row * FACE_SIZE + column] =
                        sample(source, width, height, u * width - 0.5, v * height - 0.5);
            }
        }
    }

    private static int sample(int[] source, int width, int height, double x, double y) {
        int x0 = (int) Math.floor(x);
        int y0 = (int) Math.floor(y);
        double fx = x - x0;
        double fy = y - y0;
        int left = Math.floorMod(x0, width);
        int right = Math.floorMod(x0 + 1, width);
        int top = Math.max(0, Math.min(height - 1, y0)) * width;
        int bottom = Math.max(0, Math.min(height - 1, y0 + 1)) * width;
        int result = 0xFF000000;
        for (int shift = 0; shift <= 16; shift += 8) {
            double upper = ((source[top + left] >> shift) & 0xFF) * (1 - fx)
                    + ((source[top + right] >> shift) & 0xFF) * fx;
            double lower = ((source[bottom + left] >> shift) & 0xFF) * (1 - fx)
                    + ((source[bottom + right] >> shift) & 0xFF) * fx;
            result |= (int) (upper * (1 - fy) + lower * fy + 0.5) << shift;
        }
        return result;
    }
}
