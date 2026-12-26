import os
import random
import sys
import tkinter as tk
from PIL import Image, ImageTk
import pygame


class BritishCatTakeover:

  def __init__(self, root):
    self.root = root
    self.root.attributes("-fullscreen", True)
    self.root.attributes("-topmost", True)
    self.root.configure(bg="#14141a")

    self.width = self.root.winfo_screenwidth()
    self.height = self.root.winfo_screenheight()

    self.canvas = tk.Canvas(
        self.root,
        width=self.width,
        height=self.height,
        bg="#14141a",
        highlightthickness=0,
    )
    self.canvas.pack()

    if getattr(sys, "frozen", False):
      base_dir = os.path.dirname(sys.executable)
    else:
      base_dir = os.path.dirname(os.path.abspath(__file__))

    audio_exts = (".mp3", ".wav", ".ogg", ".m4a", ".aac")

    self.source_images = []
    music_path = None

    for fname in os.listdir(base_dir):
      if not getattr(sys, "frozen", False) and fname == os.path.basename(
          __file__
      ):
        continue
      full_path = os.path.join(base_dir, fname)
      if not os.path.isfile(full_path):
        continue

      if fname.lower().endswith(audio_exts) and music_path is None:
        music_path = full_path
      else:
        try:
          img = Image.open(full_path)
          img.load()
          self.source_images.append(img)
        except Exception:
          pass

    if not self.source_images:
      raise FileNotFoundError(
          f"В папке {base_dir} не удалось открыть картинки! Файлы в папке:"
          f" {os.listdir(base_dir)}"
      )

    self.has_music = False
    if music_path:
      pygame.mixer.init()
      pygame.mixer.music.load(music_path)
      pygame.mixer.music.play(0)  # Играет 1 раз до конца
      self.has_music = True

    self.tk_images = []

    self.banner_bg = self.canvas.create_rectangle(
        self.width // 2 - 480,
        self.height // 2 - 65,
        self.width // 2 + 480,
        self.height // 2 + 65,
        fill="#000000",
        outline="#ff2a2a",
        width=4,
    )
    self.banner_text = self.canvas.create_text(
        self.width // 2,
        self.height // 2,
        text="ВАС ЗАХВАТИЛИ СЕРОСТИ!!!",
        fill="#ff2a2a",
        font=("Arial Black", 34, "bold"),
    )

    self.root.bind("<Escape>", self.close_app)
    self.blink_state = True
    self.is_finished = False

    self.spawn_cat()
    self.blink_banner()

    if self.has_music:
      self.check_music()
    else:
      self.root.after(10000, self.finish_takeover)

  def spawn_cat(self):
    if self.is_finished:
      return

    img = random.choice(self.source_images)
    target_w = random.randint(110, 260)
    aspect_ratio = img.height / img.width
    target_h = int(target_w * aspect_ratio)

    resized = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    tk_img = ImageTk.PhotoImage(resized)
    self.tk_images.append(tk_img)

    x = random.randint(0, self.width)
    y = random.randint(0, self.height)
    self.canvas.create_image(x, y, image=tk_img)

    self.canvas.tag_raise(self.banner_bg)
    self.canvas.tag_raise(self.banner_text)

    self.root.after(140, self.spawn_cat)

  def blink_banner(self):
    if self.is_finished:
      return

    self.blink_state = not self.blink_state
    color = "#ff2a2a" if self.blink_state else "#ffffff"
    self.canvas.itemconfig(self.banner_text, fill=color)
    self.root.after(280, self.blink_banner)

  def check_music(self):
    if self.is_finished:
      return

    if not pygame.mixer.music.get_busy():
      self.finish_takeover()
    else:
      self.root.after(200, self.check_music)

  def finish_takeover(self):
    if self.is_finished:
      return
    self.is_finished = True

    self.canvas.itemconfig(
        self.banner_text, text="ЗАХВАТ ОКОНЧЕН", fill="#ff2a2a"
    )
    self.canvas.tag_raise(self.banner_bg)
    self.canvas.tag_raise(self.banner_text)

    # Закрываем окно через 2.5 секунды после появления надписи
    self.root.after(2500, self.close_app)

  def close_app(self, event=None):
    if pygame.mixer.get_init():
      pygame.mixer.music.stop()
    self.root.destroy()


if __name__ == "__main__":
  root = tk.Tk()
  app = BritishCatTakeover(root)
  root.mainloop()