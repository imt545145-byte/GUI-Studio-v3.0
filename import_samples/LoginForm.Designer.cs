namespace Demo {
partial class LoginForm {
  private System.ComponentModel.IContainer components = null;
  private System.Windows.Forms.Label lblTitle;
  private System.Windows.Forms.TextBox txtUser;
  private System.Windows.Forms.TextBox txtPass;
  private System.Windows.Forms.Button btnLogin;
  private System.Windows.Forms.CheckBox chkRemember;
  private System.Windows.Forms.GroupBox grpOptions;
  private System.Windows.Forms.ComboBox cmbLang;
  private System.Windows.Forms.ProgressBar progress;
  private void InitializeComponent() {
    this.lblTitle = new System.Windows.Forms.Label();
    this.txtUser = new System.Windows.Forms.TextBox();
    this.txtPass = new System.Windows.Forms.TextBox();
    this.btnLogin = new System.Windows.Forms.Button();
    this.chkRemember = new System.Windows.Forms.CheckBox();
    this.grpOptions = new System.Windows.Forms.GroupBox();
    this.cmbLang = new System.Windows.Forms.ComboBox();
    this.progress = new System.Windows.Forms.ProgressBar();
    this.lblTitle.Font = new System.Drawing.Font("Segoe UI", 16F, System.Drawing.FontStyle.Bold);
    this.lblTitle.Location = new System.Drawing.Point(40, 24);
    this.lblTitle.Size = new System.Drawing.Size(300, 32);
    this.lblTitle.Text = "Welcome back";
    this.txtUser.Location = new System.Drawing.Point(40, 80);
    this.txtUser.Size = new System.Drawing.Size(300, 27);
    this.txtPass.Location = new System.Drawing.Point(40, 120);
    this.txtPass.Size = new System.Drawing.Size(300, 27);
    this.btnLogin.BackColor = System.Drawing.Color.FromArgb(37, 99, 235);
    this.btnLogin.ForeColor = System.Drawing.Color.White;
    this.btnLogin.Location = new System.Drawing.Point(40, 260);
    this.btnLogin.Size = new System.Drawing.Size(300, 38);
    this.btnLogin.Text = "Sign in";
    this.chkRemember.Location = new System.Drawing.Point(16, 24);
    this.chkRemember.Size = new System.Drawing.Size(120, 24);
    this.chkRemember.Text = "Remember me";
    this.chkRemember.Checked = true;
    this.cmbLang.Location = new System.Drawing.Point(16, 60);
    this.cmbLang.Size = new System.Drawing.Size(150, 28);
    this.cmbLang.Items.AddRange(new object[] { "English", "Arabic", "French" });
    this.grpOptions.Controls.Add(this.chkRemember);
    this.grpOptions.Controls.Add(this.cmbLang);
    this.grpOptions.Location = new System.Drawing.Point(40, 160);
    this.grpOptions.Size = new System.Drawing.Size(300, 96);
    this.grpOptions.Text = "Options";
    this.progress.Location = new System.Drawing.Point(40, 310);
    this.progress.Size = new System.Drawing.Size(300, 12);
    this.ClientSize = new System.Drawing.Size(380, 350);
    this.Controls.Add(this.lblTitle);
    this.Controls.Add(this.txtUser);
    this.Controls.Add(this.txtPass);
    this.Controls.Add(this.grpOptions);
    this.Controls.Add(this.btnLogin);
    this.Controls.Add(this.progress);
    this.Text = "Login";
  }
}}
