import pygame
import ydlib
import io
import base64
from pygame.locals import *

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog

import time

VERSION = 1.0

root = tk.Tk()
root.withdraw()
pygame.init()
pygame.mixer.init()

#pygame.display.set_icon(pygame.image.load("./source/images/set_icon.png"))
SCREENSIZE = (1366,  768)
screen = pygame.display.set_mode(SCREENSIZE)

windowicon = pygame.image.load(io.BytesIO(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAACAAAAAgCAYAAABzenr0AAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsIAAA7CARUoSoAAAAGHaVRYdFhNTDpjb20uYWRvYmUueG1wAAAAAAA8P3hwYWNrZXQgYmVnaW49J++7vycgaWQ9J1c1TTBNcENlaGlIenJlU3pOVGN6a2M5ZCc/Pg0KPHg6eG1wbWV0YSB4bWxuczp4PSJhZG9iZTpuczptZXRhLyI+PHJkZjpSREYgeG1sbnM6cmRmPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5LzAyLzIyLXJkZi1zeW50YXgtbnMjIj48cmRmOkRlc2NyaXB0aW9uIHJkZjphYm91dD0idXVpZDpmYWY1YmRkNS1iYTNkLTExZGEtYWQzMS1kMzNkNzUxODJmMWIiIHhtbG5zOnRpZmY9Imh0dHA6Ly9ucy5hZG9iZS5jb20vdGlmZi8xLjAvIj48dGlmZjpPcmllbnRhdGlvbj4xPC90aWZmOk9yaWVudGF0aW9uPjwvcmRmOkRlc2NyaXB0aW9uPjwvcmRmOlJERj48L3g6eG1wbWV0YT4NCjw/eHBhY2tldCBlbmQ9J3cnPz4slJgLAAAAwElEQVRYR8XXwQ7DMAgDULP//2fvlCljsKaJoT61qBJPpEitkaSZYQ7Jr/vKGICwWxfiNS5ItjWd8wE8leePIGoU1apiTLrNm5E8IsnSO+DXVJklQGVSgB971RRSAJoQfwFoQFwCUIxYAqAQsQxAEeIWAAWI2wCIEVsACBHbAIgQRwAIEMcAHCIkABwgZABsIqSAncgBfgpXST/J1PHHMdrKJxDFN59rLYARBj8/rYAorQAz+zmOFoAf+1xr24Isb1h1ZhdKUW6cAAAAAElFTkSuQmCC"))).convert()
pygame.display.set_caption("ワイヤーイメージエディタ")
pygame.display.set_icon(windowicon)
ydlib.init()

menubg = ydlib.alphasurface((0, 0, 128, 128), (1366, 140))
clock = pygame.time.Clock()

senpx = 1		#線太さ
pxx = 1			#出力解像度倍率変更(x1~x16)

keyu = 0
keyd = 0
keyr = 0
keyl = 0
keyes = 0
keysp = 0
keyw = 0
keys = 0
keysh = 0
keyb = 0

mainloop = 1

editor_x = 4		#エディタの縦点
editor_y = 6		#エディタの横
pointer_x = 0		#現在編集中の点
pointer_y = 0

outputfolder = ""
temp_p = [-1, -1]	#始点。なにもないときは-1,-1
p_list = []			#線分リスト。(消去時(Sh+Sp)時は上からが対象。線分の追加は上([0])から行う)

def escf():
	global keyu
	global keyd
	global keyr
	global keyl
	global keyes
	global keysp
	global keyw
	global keys
	global keysh
	global keyb
	global mainloop
	keyu = 0
	keyd = 0
	keyr = 0
	keyl = 0
	keyes = 0
	keysp = 0
	keyw = 0
	keys = 0
	keysh = 0
	keyb = 0
	for event in pygame.event.get():
		if event.type == QUIT:				#右上のxボタンで閉じる
			#pygame.quit()
			mainloop = 0
		if event.type == KEYDOWN:
			if event.key == K_UP:
				keyu = 1
			if event.key == K_DOWN:
				keyd = 1
			if event.key == K_RIGHT:
				keyr = 1
			if event.key == K_LEFT:
				keyl = 1
			if event.key == K_ESCAPE:
				keyes = 1
			if event.key == K_SPACE:
				keysp = 1
			if event.key == K_w:
				keyw = 1
			if event.key == K_s:
				keys = 1
			if event.key == K_b:
				keyb = 1
			event = pygame.key.get_pressed()
			if event[pygame.K_LSHIFT]:
				keysh = 1

def atai():
	global keyu
	global keyd
	global keyr
	global keyl
	global keyes
	global keysp
	global keyw
	global keys
	global keysh
	global senpx
	global pxx
	global pointer_x
	global pointer_y
	if keyw == 1:
		senpx += 1
		if senpx > 9:
			senpx = 1
	if keys == 1:
		pxx += 1
		if pxx > 16:
			pxx = 1
	if keyu == 1:
		pointer_y -= 1
		if pointer_y < 0:
			pointer_y = 0
	if keyd == 1:
		pointer_y += 1
	if keyl == 1:
		pointer_x -= 1
		if pointer_x < 0:
			pointer_x = 0
	if keyr == 1:
		pointer_x += 1

def editor():
	global editor_x
	global editor_y
	global pointer_x
	global pointer_y
	global temp_p
	global p_list
	global keysp
	global keysh
	global outputfolder
	if pointer_x >= editor_x:
		editor_x += 1
	if pointer_y >= editor_y:
		editor_y += 1
	pointx = 0
	pointy = 0
	ox = 700 - (pointer_x * 25)
	oy = 500 - (pointer_y * 25)

	pre_senpx = int(senpx * 2.5)
	for i in range(len(p_list)):
		if p_list[i][0] != (-1, -1):
			pygame.draw.line(screen, (0,255,0), (ox + p_list[i][0][0] * 25, oy + p_list[i][0][1] * 25), (ox + p_list[i][1][0] * 25, oy + p_list[i][1][1] * 25), pre_senpx)

	for ii in range(editor_y):
		for i in range(editor_x):
			pygame.draw.circle(screen, (255,255,255), (ox + (i * 25), oy + (ii * 25)), 4, 2)
			pointx += 25
		pointx = 0
		pointy += 25
	if temp_p[0] != -1 and temp_p[1] != -1:
		pygame.draw.circle(screen, (0,0,255), (ox + (temp_p[0] * 25), oy + (temp_p[1] * 25)), 9, 5)
	pygame.draw.circle(screen, (255,0,0), (ox + (pointer_x * 25), oy + (pointer_y * 25)), 7, 3)
	if keysp == 1:
		if keysh == 1:
			if temp_p[0] != -1 and temp_p[1] != -1:
				temp_p[0], temp_p[1] = -1, -1
			else:
				esc = 0
				for i in range(len(p_list)):
					if p_list[i][0][0] == pointer_x and p_list[i][0][1] == pointer_y:
						print(p_list[i][0][1])
						p_list[i][0] = (-1, -1)
					elif p_list[i][1][0] == pointer_x and p_list[i][1][1] == pointer_y:
						print(p_list[i][0][1])
						p_list[i][0] = (-1, -1)
				esc = 1
				i = 0
				#while(esc):
				#	if p_list[i][0] == (-1, -1):
				#		del p_list[i]
				#		print(i)
				#		if len(p_list) == 0:
				#			break
				#	else:
				#		i += 1
				#		if len(p_list) > i - 2:
				#			esc = 0
				#			break
		else:
			if temp_p[0] == -1 and temp_p[1] == -1:
				temp_p[0], temp_p[1] = pointer_x, pointer_y
			else:
				p_list.insert(0, [(temp_p[0], temp_p[1]), (pointer_x, pointer_y)])
				temp_p[0], temp_p[1] = -1, -1
	if keyes == 1:
		p_list.clear()
		temp_p[0], temp_p[1] = -1, -1
		editor_x = 4		#エディタの縦点
		editor_y = 6		#エディタの横
		pointer_x = 0		#現在編集中の点
		pointer_y = 0
	if keyb == 1:
		temps = pygame.surface.Surface(((pxx * (editor_x + 1) * 10), pxx * (editor_y + 1) * 10), SRCALPHA)
		temps.fill((0, 0, 255))
		
		for i in range(len(p_list)):
			if p_list[i][0] != (-1, -1):
				pygame.draw.line(temps, (255, 255, 255), (pxx * 10 + p_list[i][0][0] * 10 * pxx, pxx * 10 + p_list[i][0][1] * 10 * pxx), (pxx * 10 + p_list[i][1][0] * 10 * pxx, pxx * 10 + p_list[i][1][1] * 10 * pxx), senpx * pxx)
		ofile_path = ""
		if keysh == 1:
			temps.set_colorkey((0, 0, 255), RLEACCEL)
			ofile_path = filedialog.askdirectory(
				title="透過PNGモード：出力先を選択してください"
   		   	)
		else:
			ofile_path = filedialog.askdirectory(
				title="BB_PNGモード：出力先を選択してください"
   		   	)
		outputfolder = ofile_path
		filename = str(int(time.time())) + ".png"
		filename = outputfolder + "/" + filename
		if outputfolder != "":
			pygame.image.save(temps, filename)


while mainloop:
	screen.fill((0, 0, 0))
	escf()
	atai()
	editor()
	screen.blit(menubg, (0, 0))
	ydlib.mojihyo("Esc   リセット", screen, (255, 255, 255), 20, 10, 10)
	ydlib.mojihyo("Space 制御点追加 / Space+Shift 削除", screen, (255, 255, 255), 20, 10, 30)
	ydlib.mojihyo("B       PNGとして保存する(BB)", screen, (255, 255, 255), 20, 10, 50)
	ydlib.mojihyo("B+Shift PNGとして保存する(透過)", screen, (255, 255, 255), 20, 10, 70)
	ydlib.mojihyo("W     線太さ調整", screen, (255, 255, 255), 20, 10, 90)
	ydlib.mojihyo("S     出力画像解像度倍率変更", screen, (255, 255, 255), 20, 10, 110)

	ydlib.mojihyo("線太さ", screen, (255, 255, 255), 20, 400, 90)
	ydlib.mojihyo("解像度倍率  x", screen, (255, 255, 255), 20, 400, 110)
	ydlib.mojihyo(str(senpx), screen, (255, 255, 255), 20, 500, 90)
	ydlib.mojihyo(str(pxx), screen, (255, 255, 255), 20, 520, 110)

	kaizodo_zero = str(editor_x) + "x" + str(editor_y)
	kaizodo_t = str(pxx * (editor_x + 1) * 10) + "x" + str(pxx * (editor_y + 1) * 10)
	ydlib.mojihyo(kaizodo_t, screen, (255, 255, 255), 20, 700, 110)
	ydlib.mojihyo(kaizodo_zero, screen, (255, 255, 255), 20, 700, 90)
	ydlib.mojihyo("version", screen, (255, 255, 255), 20, 1200, 90)
	ydlib.mojihyo(str(VERSION), screen, (255, 255, 255), 25, 1250, 110)

	pygame.display.update()
	clock.tick(120)