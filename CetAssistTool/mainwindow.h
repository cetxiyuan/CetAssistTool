#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include <QClipboard>
#include <QSystemTrayIcon>

QT_BEGIN_NAMESPACE
namespace Ui { class MainWindow; }
QT_END_NAMESPACE

class MainWindow : public QMainWindow
{
    Q_OBJECT

public:
    MainWindow(QWidget *parent = nullptr);
    ~MainWindow();

private slots:
    void modeChanged(QClipboard::Mode mode);

    void on_clearButton_clicked();

private:
    Ui::MainWindow *ui;
    QClipboard *const m_clipboard;
};
#endif // MAINWINDOW_H
