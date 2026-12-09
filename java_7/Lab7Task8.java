import java.awt.*;
import java.util.*;
import javax.swing.*;

/** Настольная игра для двух игроков: броски костей, клетки-события и подсчет очков. */
public class Lab7Task8 extends JFrame {
    private static final int FINISH = 24;
    private final int[] score = {0, 0}, position = {0, 0};
    private int player = 0;
    private boolean finished = false;
    private final Lab7Task6[] dice = {new Lab7Task6(), new Lab7Task6()};
    private final JLabel[] info = {new JLabel(), new JLabel()};
    private final JLabel status = new JLabel(" ", SwingConstants.CENTER);
    private final Board board = new Board();
    private final JButton roll = new JButton("Бросить кость игрока 1");
    private final JButton replay = new JButton("Переиграть");
    private final String[] event = new String[FINISH + 1];
    private final int[] points = new int[FINISH + 1];
    private String lastAction = "";
    public Lab7Task8() {
        super("Задание 8 — игра на игровом поле");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        createEvents();
        JPanel players = new JPanel(new GridLayout(1, 2, 12, 0));
        for (int i = 0; i < 2; i++) {
            JPanel p = new JPanel(new BorderLayout());
            p.setBorder(BorderFactory.createTitledBorder("Игрок " + (i + 1)));
            p.add(dice[i], BorderLayout.CENTER);
            p.add(info[i], BorderLayout.SOUTH);
            players.add(p);
        }
        roll.addActionListener(e -> takeTurn());
        replay.setEnabled(false);
        replay.addActionListener(e -> restartGame());
        JPanel buttons = new JPanel(new FlowLayout(FlowLayout.CENTER));
        buttons.add(roll);
        buttons.add(replay);
        JPanel south = new JPanel(new BorderLayout());
        south.add(status, BorderLayout.NORTH);
        south.add(players, BorderLayout.CENTER);
        south.add(buttons, BorderLayout.SOUTH);
        add(board, BorderLayout.CENTER);
        add(south, BorderLayout.SOUTH);
        refresh();
        setSize(780, 600);
        setLocationRelativeTo(null);
    }
    private void createEvents() {
        Random r = new Random(19);
        for (int i = 1; i < FINISH; i++) {
            if (r.nextBoolean()) {
                points[i] = r.nextInt(21) - 10;
                event[i] = (points[i] >= 0 ? "+" : "") + points[i];
            } else {
                points[i] = r.nextInt(15) + 1;
                event[i] = "+" + points[i];
            }
        }
        for (int cell : new int[] {4, 9, 14, 19}) {
            points[cell] = 0;
            event[cell] = "Повтор";
        }
        for (int cell : new int[] {7, 16}) {
            points[cell] = 0;
            event[cell] = "Сброс";
        }
        event[FINISH] = "Конец";
    }
    private void takeTurn() {
        if (finished)
            return;
        int n = 1 + new Random().nextInt(6);
        dice[player].setValue(n);
        DiceSound.play();
        int target = Math.min(FINISH, position[player] + n);
        position[player] = target;
        if (target != FINISH)
            score[player] += points[target];
        if (position[player] == FINISH) {
            score[player] += 50;
            finished = true;
            roll.setEnabled(false);
            replay.setEnabled(true);
            for (Lab7Task6 die : dice)
                die.setActive(false);
            lastAction = "Игрок " + (player + 1) + " достиг клетки «Конец» и получил 50 очков.";
            int winner = score[0] == score[1] ? 0 : (score[0] > score[1] ? 0 : 1);
            String result = score[0] == score[1] ? "Ничья!" : "Победил игрок " + (winner + 1) + "!";
            JOptionPane.showMessageDialog(this, result + "\nОчки: " + score[0] + " : " + score[1]);
        } else if ("Сброс".equals(event[position[player]])) {
            score[player] = 0;
            lastAction = "Игрок " + (player + 1) + " потерял все очки. Ход переходит сопернику.";
            player = 1 - player;
        } else if ("Повтор".equals(event[position[player]])) {
            lastAction = "Игрок " + (player + 1) + " бросает кубик ещё раз.";
        } else {
            lastAction = "";
            player = 1 - player;
        }
        refresh();
    }
    private void restartGame() {
        Arrays.fill(score, 0);
        Arrays.fill(position, 0);
        player = 0;
        finished = false;
        lastAction = "Новая игра. Ход игрока 1.";
        for (Lab7Task6 die : dice) {
            die.setValue(1);
            die.setActive(true);
        }
        roll.setEnabled(true);
        replay.setEnabled(false);
        refresh();
    }
    private void refresh() {
        for (int i = 0; i < 2; i++)
            info[i].setText("Позиция: " + position[i] + " / " + FINISH + "     Очки: " + score[i]);
        status.setText(lastAction.isEmpty() ? " " : lastAction);
        roll.setText("Бросить кость игрока " + (player + 1));
        board.repaint();
    }
    private class Board extends JPanel {
        Board() {
            setPreferredSize(new Dimension(700, 380));
            setBackground(new Color(248, 248, 240));
        }
        @Override
        protected void paintComponent(Graphics raw) {
            super.paintComponent(raw);
            Graphics2D g = (Graphics2D) raw.create();
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            int cols = 6, rows = 4, cellW = Math.max(1, getWidth() / cols),
                cellH = Math.max(1, getHeight() / rows);
            for (int n = 0; n <= FINISH; n++) {
                int row = n / cols, col = n % cols;
                if (row % 2 == 1)
                    col = cols - 1 - col;
                int x = col * cellW, y = row * cellH;
                g.setColor(n == FINISH ? new Color(255, 220, 150) : Color.WHITE);
                g.fillRect(x, y, cellW, cellH);
                g.setColor(Color.GRAY);
                g.drawRect(x, y, cellW, cellH);
                g.setColor(Color.DARK_GRAY);
                g.drawString(n == 0 ? "СТАРТ" : Integer.toString(n), x + 5, y + 15);
                if (n > 0) {
                    g.setFont(g.getFont().deriveFont(11f));
                    g.drawString(event[n], x + 5, y + 31);
                }
                for (int p = 0; p < 2; p++)
                    if (position[p] == n) {
                        g.setColor(p == 0 ? new Color(40, 100, 220) : new Color(220, 65, 60));
                        int ox = x + cellW / 2 + (p == 0 ? -9 : 9) - 8, oy = y + cellH - 23;
                        g.fillOval(ox, oy, 16, 16);
                    }
            }
            g.dispose();
        }
    }
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new Lab7Task8().setVisible(true));
    }
}
