import java.awt.*;
import java.awt.event.*;
import java.util.*;
import javax.swing.*;

/** Анимация шариков из заданий 7–8 лабораторной №6 с лимитом и бегущей строкой. */
public class Lab7Task3 extends JFrame {
    private final BallPanel field = new BallPanel();
    private final Ticker ticker = new Ticker();
    private final javax.swing.Timer timer;
    private int limit = 20;
    public Lab7Task3() {
        super("Задание 3 — шарики и бегущая строка");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        JButton start = new JButton("Запуск"), stop = new JButton("Остановка");
        JSpinner max = new JSpinner(new SpinnerNumberModel(20, 1, 200, 1));
        timer = new javax.swing.Timer(20, e -> {
            field.step();
            ticker.advance();
            field.repaint();
        });
        start.addActionListener(e -> timer.start());
        stop.addActionListener(e -> timer.stop());
        max.addChangeListener(e -> {
            limit = (Integer) max.getValue();
            field.setLimit(limit);
            updateTicker();
        });
        JPanel bar = new JPanel(new FlowLayout(FlowLayout.LEFT));
        bar.add(start);
        bar.add(stop);
        bar.add(new JLabel("Максимум шариков:"));
        bar.add(max);
        add(bar, BorderLayout.NORTH);
        add(field, BorderLayout.CENTER);
        add(ticker, BorderLayout.SOUTH);
        field.addMouseListener(new MouseAdapter() {
            @Override
            public void mousePressed(MouseEvent e) {
                field.addBall(e.getX(), e.getY());
                updateTicker();
            }
        });
        setSize(720, 480);
        setLocationRelativeTo(null);
        timer.start();
    }
    private void updateTicker() {
        ticker.setMessage("Шариков: " + field.balls.size() + " / " + limit + "     •     ");
    }
    private static class Ticker extends JPanel {
        private String message = "Шариков: 0 / 20     •     ";
        private int offset;
        Ticker() {
            setPreferredSize(new Dimension(100, 30));
            setBackground(new Color(238, 238, 238));
        }
        void setMessage(String value) {
            if (!message.equals(value)) {
                message = value;
                repaint();
            }
        }
        void advance() {
            offset -= 2;
            FontMetrics fm = getFontMetrics(getFont());
            int cycle = fm.stringWidth(message) + 50;
            if (-offset >= cycle)
                offset = 0;
            repaint();
        }
        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            g.setColor(getForeground());
            FontMetrics fm = g.getFontMetrics();
            int cycle = fm.stringWidth(message) + 50;
            int x = offset;
            while (x < getWidth()) {
                g.drawString(message, x, ((getHeight() - fm.getHeight()) / 2) + fm.getAscent());
                x += cycle;
            }
        }
    }
    private static class Ball {
        private static final Color[] PASTEL_COLORS = {new Color(0xFFCBE1), new Color(0xD6E5BD),
            new Color(0xF9E1A8), new Color(0xBCD8EC), new Color(0xDCCCEC), new Color(0xFFDAB4)};
        int x, y, radius;
        double dx, dy;
        Color color;
        Ball(int x, int y) {
            this.x = x;
            this.y = y;
            Random random = new Random();
            radius = random.nextInt(50) + 5;
            double speed = 2 + random.nextDouble() * 8;
            dx = speed * Math.cos(Math.PI / 4);
            dy = -speed * Math.sin(Math.PI / 4);
            color = PASTEL_COLORS[random.nextInt(PASTEL_COLORS.length)];
        }
        void move(int width, int height) {
            x += (int) Math.round(dx);
            y += (int) Math.round(dy);
            if (x - radius < 0 || x + radius > width)
                dx = -dx;
            if (y - radius < 0 || y + radius > height)
                dy = -dy;
            x = Math.max(radius, Math.min(width - radius, x));
            y = Math.max(radius, Math.min(height - radius, y));
        }
        void draw(Graphics g) {
            g.setColor(color);
            g.fillOval(x - radius, y - radius, radius * 2, radius * 2);
        }
    }
    private static class BallPanel extends JPanel {
        final java.util.List<Ball> balls = new ArrayList<>();
        int limit = 20;
        BallPanel() {
            setBackground(new Color(248, 244, 230));
            setOpaque(true);
        }
        void setLimit(int n) {
            limit = n;
            while (balls.size() > limit)
                balls.remove(balls.size() - 1);
        }
        void addBall(int x, int y) {
            if (balls.size() < limit)
                balls.add(new Ball(x, y));
        }
        void step() {
            for (Ball b : balls)
                b.move(getWidth(), getHeight());
        }
        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            for (Ball b : balls)
                b.draw(g);
        }
    }
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new Lab7Task3().setVisible(true));
    }
}
