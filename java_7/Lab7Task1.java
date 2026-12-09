import java.awt.*;
import javax.swing.*;
import javax.swing.table.DefaultTableModel;

/** Swing-компоненты и переключение Look and Feel. */
public class Lab7Task1 extends JFrame {
    private final JPanel content = new JPanel(new BorderLayout(8, 8));

    public Lab7Task1() {
        super("Задание 1 — Java и Look and Feel");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        String[] columns = {"Язык", "Автор", "Год"};
        Object[][] data = {{"Си", "Деннис Ритчи", 1972}, {"C++", "Бьерн Страуструп", 1983},
            {"Python", "Гвидо ван Россум", 1991}, {"Java", "Джеймс Гослинг", 1995},
            {"JavaScript", "Брендон Айк", 1995}, {"C#", "Андерс Хейлсберг", 2001},
            {"Scala", "Мартин Одерски", 2003}};
        JTable table = new JTable(new DefaultTableModel(data, columns) {
            @Override
            public boolean isCellEditable(int row, int col) {
                return false;
            }
        });
        content.setBorder(BorderFactory.createEmptyBorder(10, 10, 10, 10));
        JComboBox<String> laf = new JComboBox<>();
        for (UIManager.LookAndFeelInfo info : UIManager.getInstalledLookAndFeels())
            laf.addItem(info.getName());
        laf.addActionListener(e -> {
            String selected = (String) laf.getSelectedItem();
            for (UIManager.LookAndFeelInfo info : UIManager.getInstalledLookAndFeels()) {
                if (info.getName().equals(selected)) {
                    try {
                        UIManager.setLookAndFeel(info.getClassName());
                        SwingUtilities.updateComponentTreeUI(this);
                        pack();
                    } catch (Exception ex) {
                        JOptionPane.showMessageDialog(
                            this, ex.getMessage(), "Ошибка LAF", JOptionPane.ERROR_MESSAGE);
                    }
                    break;
                }
            }
        });
        JPanel controls = new JPanel(new FlowLayout(FlowLayout.LEFT));
        controls.add(new JLabel("Look and Feel:"));
        controls.add(laf);
        controls.add(new JButton("Кнопка"));
        controls.add(new JCheckBox("Флажок"));
        JRadioButton radio = new JRadioButton("Переключатель");
        controls.add(radio);
        controls.add(new JComboBox<>(new String[] {"Java", "Python", "C++"}));
        content.add(controls, BorderLayout.NORTH);
        content.add(new JScrollPane(table), BorderLayout.CENTER);
        setContentPane(content);
        setSize(760, 360);
        setLocationRelativeTo(null);
        laf.setSelectedItem(UIManager.getLookAndFeel().getName());
    }
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> new Lab7Task1().setVisible(true));
    }
}
