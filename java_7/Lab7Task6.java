import java.awt.*;
import java.awt.event.*;
import java.io.File;
import java.util.Random;
import javax.sound.sampled.*;
import javax.swing.*;

/** Игральная кость JavaBean с цветами, числом точек и переключаемой активностью. */
public class Lab7Task6 extends JComponent {
    private Color dotColor = Color.BLACK, faceColor = Color.WHITE;
    private int value = 1;
    private boolean active = true;
    public Lab7Task6() {
        setPreferredSize(new Dimension(100, 100));
        setMinimumSize(new Dimension(50, 50));
        setBackground(UIManager.getColor("Panel.background"));
        setOpaque(true);
        addMouseListener(new MouseAdapter() {
            @Override
            public void mouseClicked(MouseEvent e) {
                if (active) {
                    setValue(1 + new Random().nextInt(6));
                    playRollSound();
                }
            }
        });
    }
    private void playRollSound() {
        DiceSound.play();
    }
    public Color getDotColor() {
        return dotColor;
    }
    public void setDotColor(Color c) {
        Color old = dotColor;
        dotColor = c;
        firePropertyChange("dotColor", old, c);
        repaint();
    }
    public Color getFaceColor() {
        return faceColor;
    }
    public void setFaceColor(Color c) {
        Color old = faceColor;
        faceColor = c;
        firePropertyChange("faceColor", old, c);
        repaint();
    }
    public int getValue() {
        return value;
    }
    public void setValue(int n) {
        if (n < 1 || n > 6)
            throw new IllegalArgumentException("Число точек должно быть от 1 до 6");
        int old = value;
        value = n;
        firePropertyChange("value", old, n);
        repaint();
    }
    public boolean isActive() {
        return active;
    }
    public void setActive(boolean b) {
        boolean old = active;
        active = b;
        firePropertyChange("active", old, b);
        repaint();
    }
    @Override
    protected void paintComponent(Graphics raw) {
        super.paintComponent(raw);
        Graphics2D g = (Graphics2D) raw.create();
        Color background = getBackground();
        g.setColor(background != null ? background : Color.WHITE);
        g.fillRect(0, 0, getWidth(), getHeight());
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        int size = Math.min(getWidth(), getHeight()) - 12, x = (getWidth() - size) / 2,
            y = (getHeight() - size) / 2;
        g.setColor(faceColor);
        g.fillRoundRect(x, y, size, size, 18, 18);
        g.setColor(Color.GRAY);
        g.setStroke(new BasicStroke(2));
        g.drawRoundRect(x, y, size, size, 18, 18);
        int d = Math.max(6, size / 8), a = x + size / 4, b = x + size / 2, c = x + 3 * size / 4,
            u = y + size / 4, v = y + size / 2, w = y + 3 * size / 4;
        int[][][] p = {{}, {{b, v}}, {{a, u}, {c, w}}, {{a, u}, {b, v}, {c, w}},
            {{a, u}, {c, u}, {a, w}, {c, w}}, {{a, u}, {c, u}, {b, v}, {a, w}, {c, w}},
            {{a, u}, {c, u}, {a, v}, {c, v}, {a, w}, {c, w}}};
        g.setColor(dotColor);
        for (int[] q : p[value])
            g.fillOval(q[0] - d / 2, q[1] - d / 2, d, d);
        if (!active) {
            g.setColor(new Color(255, 255, 255, 150));
            g.fillRoundRect(x, y, size, size, 18, 18);
        }
        g.dispose();
    }
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            JFrame f = new JFrame("Проверка кости");
            f.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            f.add(new Lab7Task6());
            f.pack();
            f.setLocationRelativeTo(null);
            f.setVisible(true);
        });
    }
}

/** Plays the dice effect through Java Sound without opening an external media player. */
final class DiceSound {
    private static Clip clip;

    private DiceSound() {}

    static void play() {
        Thread playback = new Thread(() -> {
            synchronized (DiceSound.class) {
                try {
                    if (clip == null || !clip.isOpen()) {
                        File sound = new File("dice-roll-sound.wav");
                        if (!sound.isFile()) {
                            System.err.println("Sound file not found: " + sound.getAbsolutePath());
                            return;
                        }
                        try (AudioInputStream input = AudioSystem.getAudioInputStream(sound)) {
                            clip = AudioSystem.getClip();
                            clip.open(input);
                        }
                    }
                    if (clip.isRunning())
                        clip.stop();
                    clip.setFramePosition(0);
                    clip.start();
                } catch (Exception e) {
                    System.err.println("Could not play dice sound: " + e.getMessage());
                }
            }
        }, "dice-sound-playback");
        playback.setDaemon(true);
        playback.start();
}
}
