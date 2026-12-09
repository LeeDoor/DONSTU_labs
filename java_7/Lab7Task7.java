import java.awt.*;
import java.awt.image.BufferedImage;
import java.beans.*;

/** BeanInfo-метаданные и программно созданные 16x16 иконки компонентов заданий 5–6. */
class Lab7Task5BeanInfo extends SimpleBeanInfo {
    @Override
    public PropertyDescriptor[] getPropertyDescriptors() {
        try {
            return new PropertyDescriptor[] {new PropertyDescriptor("background", Lab7Task5.class),
                new PropertyDescriptor("upperText", Lab7Task5.class),
                new PropertyDescriptor("centerText", Lab7Task5.class),
                new PropertyDescriptor("downText", Lab7Task5.class)};
        } catch (IntrospectionException e) {
            return null;
        }
    }
    @Override
    public Image getIcon(int kind) {
        return BeanIcons.panel();
    }
}
class Lab7Task6BeanInfo extends SimpleBeanInfo {
    @Override
    public PropertyDescriptor[] getPropertyDescriptors() {
        try {
            return new PropertyDescriptor[] {new PropertyDescriptor("dotColor", Lab7Task6.class),
                new PropertyDescriptor("faceColor", Lab7Task6.class),
                new PropertyDescriptor("value", Lab7Task6.class),
                new PropertyDescriptor("active", Lab7Task6.class)};
        } catch (IntrospectionException e) {
            return null;
        }
    }
    @Override
    public Image getIcon(int kind) {
        return BeanIcons.die();
    }
}
final class BeanIcons {
    static Image panel() {
        BufferedImage i = new BufferedImage(16, 16, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = i.createGraphics();
        g.setColor(new Color(230, 235, 245));
        g.fillRect(1, 1, 14, 14);
        g.setColor(Color.GRAY);
        g.drawRect(1, 1, 14, 14);
        g.setColor(Color.BLUE);
        g.drawLine(3, 5, 12, 5);
        g.drawLine(3, 8, 12, 8);
        g.drawLine(3, 11, 12, 11);
        g.dispose();
        return i;
    }
    static Image die() {
        BufferedImage i = new BufferedImage(16, 16, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = i.createGraphics();
        g.setColor(Color.WHITE);
        g.fillRoundRect(1, 1, 14, 14, 4, 4);
        g.setColor(Color.DARK_GRAY);
        g.drawRoundRect(1, 1, 14, 14, 4, 4);
        g.fillOval(4, 4, 3, 3);
        g.fillOval(9, 9, 3, 3);
        g.dispose();
        return i;
    }
}

public class Lab7Task7 {
    public static void main(String[] args) {
        javax.swing.SwingUtilities.invokeLater(() -> {
            javax.swing.JFrame frame = new javax.swing.JFrame("Проверка JavaBeans — задания 5–7");
            frame.setDefaultCloseOperation(javax.swing.JFrame.EXIT_ON_CLOSE);
            frame.setLayout(new java.awt.GridLayout(1, 2, 12, 12));
            Lab7Task5 labels = new Lab7Task5();
            labels.setUpperText("JavaBean: метки");
            labels.setCenterText("Центр");
            labels.setDownText("Нижняя метка");
            frame.add(labels);
            frame.add(new Lab7Task6());
            frame.pack();
            frame.setLocationRelativeTo(null);
            frame.setVisible(true);
        });
    }
}
