import javax.swing.*; import java.awt.*;
public class Calc extends JFrame {
  public Calc() {
    super("Mini Calculator");
    setSize(300, 220);
    JPanel panel = new JPanel(); panel.setBounds(0,0,300,220); panel.setBackground(new Color(240,244,248));
    JTextField display = new JTextField(); display.setBounds(16, 16, 268, 36);
    JButton b1 = new JButton("Add"); b1.setBounds(16, 70, 80, 34);
    JButton b2 = new JButton("Sub"); b2.setBounds(110, 70, 80, 34);
    JButton b3 = new JButton("Clear"); b3.setBounds(204, 70, 80, 34); b3.setBackground(Color.RED); b3.setForeground(Color.WHITE);
    JLabel hint = new JLabel("Enter a number"); hint.setBounds(16, 120, 200, 24);
    JCheckBox sci = new JCheckBox("Scientific mode"); sci.setBounds(16, 150, 200, 24);
    getContentPane().add(panel); panel.add(display); panel.add(b1); panel.add(b2); panel.add(b3); panel.add(hint); panel.add(sci);
  }
}
