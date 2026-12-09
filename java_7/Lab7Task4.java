import java.awt.*;
import java.awt.geom.Path2D;
import javax.swing.*;

/** Интерактивный график одной из трех функций. */
public class Lab7Task4 extends JFrame {
    private final Plot plot = new Plot();
    private final JTextField from = new JTextField("-6.28", 7), to = new JTextField("6.28", 7);
    private final JComboBox<String> function =
        new JComboBox<>(new String[] {"sin(x)", "sin(x*x) + cos(x*x)", "2*sin(x) + cos(2*x)"});
    public Lab7Task4() {
        super("Задание 4 — график функции");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        JButton apply = new JButton("Построить"), color = new JButton("Цвет кривой…");
        apply.addActionListener(e -> updatePlot());
        function.addActionListener(e -> updatePlot());
        color.addActionListener(e -> {
            Color c = JColorChooser.showDialog(this, "Цвет кривой", plot.curveColor);
            if (c != null) {
                plot.curveColor = c;
                plot.repaint();
            }
        });
        JPanel controls = new JPanel(new FlowLayout(FlowLayout.LEFT));
        controls.add(new JLabel("От:"));
        controls.add(from);
        controls.add(new JLabel("До:"));
        controls.add(to);
        controls.add(function);
        controls.add(color);
        controls.add(apply);
        plot.setPreferredSize(new Dimension(700, 460));
        add(controls, BorderLayout.NORTH);
        add(plot, BorderLayout.CENTER);
        setSize(850, 580);
        setLocationRelativeTo(null);
        updatePlot();
    }
    private void updatePlot() {
        try {
            double a = Double.parseDouble(from.getText()), b = Double.parseDouble(to.getText());
            if (!Double.isFinite(a) || !Double.isFinite(b) || a >= b)
                throw new IllegalArgumentException();
            plot.minX = a;
            plot.maxX = b;
            plot.mode = function.getSelectedIndex();
            plot.repaint();
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this,
                "Введите конечные числа, где нижняя граница меньше верхней.",
                "Некорректный интервал", JOptionPane.WARNING_MESSAGE);
        }
    }
    private static class Plot extends JPanel {
        double minX = -6.28, maxX = 6.28;
        int mode = 0;
        Color curveColor = new Color(35, 90, 190);
        double f(double x) {
            switch (mode) {
                case 1:
                    return Math.sin(x * x) + Math.cos(x * x);
                case 2:
                    return 2 * Math.sin(x) + Math.cos(2 * x);
                default:
                    return Math.sin(x);
            }
        }
        @Override
        protected void paintComponent(Graphics gr) {
            super.paintComponent(gr);
            Graphics2D g = (Graphics2D) gr.create();
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            int w = getWidth(), h = getHeight(), pad = 35;
            double ymin = -3, ymax = 3;
            g.setColor(new Color(235, 235, 235));
            for (int i = 0; i <= 10; i++) {
                int x = pad + i * (w - 2 * pad) / 10;
                g.drawLine(x, pad, x, h - pad);
                int y = pad + i * (h - 2 * pad) / 10;
                g.drawLine(pad, y, w - pad, y);
            }
            int zeroX = pad + (int) ((0 - minX) / (maxX - minX) * (w - 2 * pad));
            int zeroY = pad + (int) ((ymax) / (ymax - ymin) * (h - 2 * pad));
            g.setColor(Color.DARK_GRAY);
            g.drawLine(pad, zeroY, w - pad, zeroY);
            if (zeroX >= pad && zeroX <= w - pad)
                g.drawLine(zeroX, pad, zeroX, h - pad);
            Path2D path = new Path2D.Double();
            for (int i = 0; i <= w - 2 * pad; i++) {
                double x = minX + (maxX - minX) * i / (w - 2.0 * pad), y = f(x);
                int px = pad + i, py = pad + (int) ((ymax - y) / (ymax - ymin) * (h - 2 * pad));
                if (i == 0)
                    path.moveTo(px, py);
                else
                    path.lineTo(px, py);
            }
            g.setStroke(new BasicStroke(2));
            g.setColor(curveColor);
            g.draw(path);
            g.dispose();
        }
    }
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new Lab7Task4().setVisible(true));
    }
}
