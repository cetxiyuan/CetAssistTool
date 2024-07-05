#include "mainwindow.h"
#include "ui_mainwindow.h"
#include "version.h"

#include <QDateTime>
#include <QDebug>

#include <QProcess>

#define CETASSISTTOOL_VERSION   "CetAssistTool V" APP_VERSION " " TIP_VERSION

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
    , m_clipboard(QApplication::clipboard())
{
    ui->setupUi(this);
    ui->textEdit->setReadOnly(true);
    ui->textEdit->setFont(QFont("Microsoft YaHei", 9));
    setWindowTitle(tr(CETASSISTTOOL_VERSION));
    QApplication::setQuitOnLastWindowClosed(false);
    
    connect(m_clipboard, &QClipboard::changed, this, &MainWindow::modeChanged);

    // 创建系统托盘图标
    QSystemTrayIcon *trayIcon = new QSystemTrayIcon(QIcon(":images/favorite.png"), this);
    QMenu *menu = new QMenu(this);
    menu->addAction(tr("退出"), qApp, &QApplication::quit);
    trayIcon->setContextMenu(menu);
    trayIcon->setToolTip(tr(CETASSISTTOOL_VERSION));
    connect(trayIcon, &QSystemTrayIcon::activated, this, 
        [=](QSystemTrayIcon::ActivationReason activationReason) { // 托盘图标被激活后进行处理
        if (QSystemTrayIcon::Trigger == activationReason) {
            Qt::WindowStates states = windowState();
            if (states & Qt::WindowMaximized) {
                showMaximized();
            } else {
                showNormal();
            }
        }
    });
    trayIcon->show();
    showMinimized();
}

MainWindow::~MainWindow()
{
    delete ui;
}

void MainWindow::modeChanged(QClipboard::Mode mode)
{
    //qDebug() << "mode" << mode << "ownsClipboard" << m_clipboard->ownsClipboard();
    if (m_clipboard->ownsClipboard()) // 当前软件的复制 不再记录
        return;
    
    if (QClipboard::Clipboard != mode)
        return;
    
    QString text = m_clipboard->text(mode);
    //qDebug() << "text" << text;
    if (!text.isEmpty() && text.length() < 1 * 1024 * 1024) {
        QString dataTime = tr("[%1]").arg(QDateTime::currentDateTime()
            .toString("yyyy-MM-ddThh:mm:ss"));
        ui->textEdit->moveCursor(QTextCursor::Start, QTextCursor::MoveAnchor);
        ui->textEdit->insertHtml(tr("<div><b>%1</b><br>").arg(dataTime));
        ui->textEdit->insertHtml(tr("<pre>%1</pre><br></div>").arg(text.toHtmlEscaped()));
    }
}


void MainWindow::on_clearButton_clicked()
{
    ui->textEdit->clear();
}
