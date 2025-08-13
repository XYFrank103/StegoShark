from PyQt6.QtWidgets import QFileDialog

def get_image_file(parent):
    return QFileDialog.getOpenFileName(parent, "Select Image", "", "Images (*.png *.bmp *.tiff)")

def get_any_file(parent):
    return QFileDialog.getOpenFileName(parent, "Select File", "", "All Files (*)")

def save_image_file(parent):
    return QFileDialog.getSaveFileName(parent, "Save Image", "", "PNG Image (*.png)")

def save_text_file(parent):
    return QFileDialog.getSaveFileName(parent, "Save Text", "", "Text Files (*.txt)")

def save_any_file(parent):
    return QFileDialog.getSaveFileName(parent, "Save File", "", "All Files (*)")
