import java.awt.*;
import java.awt.event.*;
import java.awt.image.BufferedImage;
import java.io.File;
import javax.imageio.ImageIO;
import javax.swing.*;

/** Управление фильтрами изображения из задания 5–6 лабораторной №6. */
public class Lab7Task2 extends JFrame {
    private final ImagePanel imagePanel = new ImagePanel();
    private final JLabel status =
        new JLabel("Откройте JPEG или GIF; щелчок по изображению применяет выбранное действие.");
    private String filter = "Поворот 180°";
    public Lab7Task2() {
        super("Задание 2 — изображение и фильтры");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        JButton open = new JButton("Открыть изображение…");
        open.addActionListener(e -> chooseImage());
        JComboBox<String> filters =
            new JComboBox<>(new String[] {"Поворот 180°", "Оттенки серого", "Размытие"});
        filters.addActionListener(e -> filter = (String) filters.getSelectedItem());
        JPanel controls = new JPanel(new FlowLayout(FlowLayout.LEFT));
        controls.add(open);
        controls.add(new JLabel("Действие по щелчку:"));
        controls.add(filters);
        add(controls, BorderLayout.NORTH);
        add(imagePanel, BorderLayout.CENTER);
        add(status, BorderLayout.SOUTH);
        imagePanel.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseClicked(MouseEvent e) {
                applyFilter();
            }
        });
        setSize(800, 600);
        setLocationRelativeTo(null);
    }
    private void chooseImage() {
        JFileChooser chooser = new JFileChooser();
        if (chooser.showOpenDialog(this) == JFileChooser.APPROVE_OPTION)
            try {
                imagePanel.original = ImageIO.read(chooser.getSelectedFile());
                imagePanel.current = copy(imagePanel.original);
                status.setText("Загружено: " + chooser.getSelectedFile().getName());
                imagePanel.repaint();
            } catch (Exception ex) {
                JOptionPane.showMessageDialog(
                    this, "Не удалось прочитать изображение: " + ex.getMessage());
            }
    }
    private void applyFilter() {
        if (imagePanel.current == null)
            return;
        BufferedImage src = imagePanel.current,
                      out = new BufferedImage(
                          src.getWidth(), src.getHeight(), BufferedImage.TYPE_INT_ARGB);
        if (filter.equals("Поворот 180°"))
            for (int y = 0; y < src.getHeight(); y++)
                for (int x = 0; x < src.getWidth(); x++)
                    out.setRGB(src.getWidth() - 1 - x, src.getHeight() - 1 - y, src.getRGB(x, y));
        else if (filter.equals("Оттенки серого"))
            for (int y = 0; y < src.getHeight(); y++)
                for (int x = 0; x < src.getWidth(); x++) {
                    int c = src.getRGB(x, y),
                        g = (((c >> 16) & 255) + ((c >> 8) & 255) + (c & 255)) / 3;
                    out.setRGB(x, y, (c & 0xff000000) | (g << 16) | (g << 8) | g);
                }
        else {
            for (int y = 0; y < src.getHeight(); y++)
                for (int x = 0; x < src.getWidth(); x++) {
                    long a = 0, r = 0, g = 0, b = 0;
                    int n = 0;
                    for (int yy = Math.max(0, y - 1); yy <= Math.min(src.getHeight() - 1, y + 1);
                         yy++)
                        for (int xx = Math.max(0, x - 1); xx <= Math.min(src.getWidth() - 1, x + 1);
                             xx++) {
                            int c = src.getRGB(xx, yy);
                            a += (c >>> 24) & 255;
                            r += (c >> 16) & 255;
                            g += (c >> 8) & 255;
                            b += c & 255;
                            n++;
                        }
                    out.setRGB(x, y,
                        ((int) (a / n) << 24) | ((int) (r / n) << 16) | ((int) (g / n) << 8)
                            | (int) (b / n));
                }
        }
        imagePanel.current = out;
        imagePanel.repaint();
        status.setText("Применено: " + filter);
    }
    private static BufferedImage copy(BufferedImage in) {
        BufferedImage b =
            new BufferedImage(in.getWidth(), in.getHeight(), BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = b.createGraphics();
        g.drawImage(in, 0, 0, null);
        g.dispose();
        return b;
    }
    private static class ImagePanel extends JPanel {
        BufferedImage original, current;
        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            if (current == null)
                return;
            double s = Math.min((double) getWidth() / current.getWidth(),
                (double) getHeight() / current.getHeight());
            int w = (int) (current.getWidth() * s), h = (int) (current.getHeight() * s);
            g.drawImage(current, (getWidth() - w) / 2, (getHeight() - h) / 2, w, h, null);
        }
    }
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new Lab7Task2().setVisible(true));
    }
}
