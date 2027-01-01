package com.neonbubbles.iconpack;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.content.pm.ResolveInfo;
import android.graphics.Color;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import java.io.InputStream;
import java.util.List;
import java.util.Scanner;
import java.util.TreeSet;

/** Shows how many installed apps have an icon, and lets the user share the ones that don't. */
public class MainActivity extends Activity {
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        String filter = "";
        try (InputStream in = getAssets().open("appfilter.xml");
             Scanner s = new Scanner(in, "UTF-8").useDelimiter("\\A")) {
            filter = s.next();
        } catch (Exception ignored) { }

        Intent q = new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);
        List<ResolveInfo> all = getPackageManager().queryIntentActivities(q, 0);
        TreeSet<String> missing = new TreeSet<String>(String.CASE_INSENSITIVE_ORDER);
        int total = 0;
        for (ResolveInfo r : all) {
            String pkg = r.activityInfo.packageName;
            if (pkg.equals("com.neonbubbles.iconpack") || pkg.equals("io.github.nkallergis.papercircles")) continue; // The themes.
            total++;
            String c = pkg + "/" + r.activityInfo.name;
            if (!filter.contains("{" + c + "}")) missing.add(r.loadLabel(getPackageManager()) + " | " + c);
        }
        final StringBuilder list = new StringBuilder();
        for (String m : missing) list.append(m).append('\n');

        int p = (int) (24 * getResources().getDisplayMetrics().density);
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(p, p * 2, p, p);
        box.addView(text(getApplicationInfo().loadLabel(getPackageManager()).toString(), 28, color("accent")));
        box.addView(text("Choose this icon pack in your launcher's settings.\n\n"
                + (total - missing.size()) + " of " + total + " apps have their own icon.", 16, Color.WHITE));
        if (!missing.isEmpty()) {
            Button copy = new Button(this);
            copy.setText("Copy list");
            copy.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) {
                    ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE))
                            .setPrimaryClip(ClipData.newPlainText("Missing apps", list.toString()));
                    Toast.makeText(MainActivity.this, "Copied", Toast.LENGTH_SHORT).show();
                }
            });
            box.addView(copy);
            Button b = new Button(this);
            b.setText("Share missing apps");
            b.setOnClickListener(new View.OnClickListener() {
                @Override public void onClick(View v) {
                    Intent i = new Intent(Intent.ACTION_SEND).setType("text/plain")
                            .putExtra(Intent.EXTRA_TEXT, list.toString());
                    startActivity(Intent.createChooser(i, "Share missing apps"));
                }
            });
            box.addView(b);
            TextView t = text(list.toString(), 12, color("soft"));
            t.setTextIsSelectable(true);
            box.addView(t);
        }
        ScrollView sv = new ScrollView(this);
        sv.setBackgroundColor(color("background"));
        sv.setFillViewport(true);
        sv.addView(box);
        setContentView(sv);
    }

    /** One of the theme's colours, written by themes.py. */
    private int color(String name) {
        return getResources().getColor(getResources().getIdentifier(name, "color", getPackageName()));
    }

    private TextView text(String s, int sp, int color) {
        TextView t = new TextView(this);
        t.setText(s); t.setTextSize(sp); t.setTextColor(color);
        t.setGravity(Gravity.START); t.setPadding(0, 16, 0, 16);
        return t;
    }
}
