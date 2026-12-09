import java.awt.*;
import javax.swing.*;

/** JavaBean-панель с верхней, центральной и нижней метками. */
public class Lab7Task5 extends JPanel {
    private final JLabel upperLabel = new JLabel("Верхняя метка"),
                         centerLabel = new JLabel("Центральная метка"),
                         downLabel = new JLabel("Нижняя метка");
    public Lab7Task5() {
        setLayout(new BorderLayout());
        upperLabel.setFont(new Font("Dialog", Font.BOLD | Font.ITALIC, 10));
        upperLabel.setHorizontalAlignment(SwingConstants.LEFT);
        centerLabel.setFont(new Font("Dialog", Font.BOLD, 18));
        centerLabel.setHorizontalAlignment(SwingConstants.CENTER);
        downLabel.setFont(new Font("Dialog", Font.BOLD | Font.ITALIC, 10));
        downLabel.setHorizontalAlignment(SwingConstants.RIGHT);
        add(upperLabel, BorderLayout.NORTH);
        add(centerLabel, BorderLayout.CENTER);
        add(downLabel, BorderLayout.SOUTH);
        setPreferredSize(new Dimension(300, 120));
    }
    public String getUpperText() {
        return upperLabel.getText();
    }
    public void setUpperText(String s) {
        upperLabel.setText(s);
    }
    public String getCenterText() {
        return centerLabel.getText();
    }
    public void setCenterText(String s) {
        centerLabel.setText(s);
    }
    public String getDownText() {
        return downLabel.getText();
    }
    public void setDownText(String s) {
        downLabel.setText(s);
    }
    @Override
    public Color getBackground() {
        return super.getBackground();
    }
    @Override
    public void setBackground(Color c) {
        super.setBackground(c);
        if (upperLabel != null) {
            upperLabel.setOpaque(false);
            centerLabel.setOpaque(false);
            downLabel.setOpaque(false);
            repaint();
        }
    }
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            JFrame frame = new JFrame("Проверка компонента с метками");
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.add(new Lab7Task5());
            frame.pack();
            frame.setLocationRelativeTo(null);
            frame.setVisible(true);
        });
    }
}
