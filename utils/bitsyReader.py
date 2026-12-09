from PIL import Image
import numpy as np
from pathlib import Path
import copy
import os

def loadHtml(html):
    with open(html, 'r', encoding="utf-8") as htmlR:
        return htmlR.read().split('\n') # readlines() puts \n at the end of every item and i couldnt remove it



def readContent(data):
    # available content to parse (at the moment lol): palletes, tiles

    parsedData = {
        'palletes': {}, # i cant use a simple list and use its indexes because bitsy intends to assign numbers in order, 
#                        but if you delete something at the beggining, bitsy doesnt update the indexes, it stays like (0, 1, 3)
#                        and when parsing to an actual list, bitsy indexes will become a mess
        'tiles': {}
    }

    readingRightNow = None
    currentIndex = None
    currentIndent = None

    for line in data: 
        if line == '' or line == '\n' or line == ' ': # blank lines are considered the end of values (after a pallete, a new line means that the data is done)
            readingRightNow = None
            
        if readingRightNow is not None: # are you reading values of something? if yes, keep reading it!
            match readingRightNow:
                case 'pal':
                    # notice if its actually a value or its an attribute, like "NAME"
                    if ' ' in line: # attribute
                        print(f"ATTR! {line}")
                    else:
                        rgbColor = tuple(int(value) for value in line.split(','))
                        currentIndent.append(rgbColor)
                        print(f"Parsed new color in pallete {currentIndex}: {rgbColor} | Colors in this pallete: {len(currentIndent)}")
                case 'tile':
                    if ' ' in line: # attribute
                        lineAttributes = line.split(' ')
                        print(f"ATTR! {line}")
                        match lineAttributes[0]:
                            case 'NAME':
                                currentIndent['name'] = lineAttributes[-1]
                    else:
                        try:
                            lineOfPixels = []
                            for value in line.split(','):
                                if len(value) > 2: # for some reason, bitsy sometimes doesnt erase the color in a correct way, and leaves parts of the number, so it stays like: 2747 (old 27, new 47)
                                    value = value[0:2]
                                lineOfPixels.append(int(value))
                        except:
                            pass
                        currentIndent['pixels'].append(lineOfPixels)
                        print(f"Added line {len(currentIndent['pixels'])-1} to tile {currentIndex}: {lineOfPixels}")
                

        else: # if not, you need to keep checking new data
            lineArguments = line.split(' ') # you need to verify if a new thing (palletes, rooms, sprites) is coming
            match lineArguments[0]:
                case 'PAL': # when a new pallete is coming, it refers as PAL 0 in the html
                    currentIndex = lineArguments[-1]
                    readingRightNow = 'pal'
                    parsedData['palletes'][currentIndex] = []
                    currentIndent = parsedData['palletes'][currentIndex]
                    print(f"Reading pallete {currentIndex}")
                case 'ROOM':
                    readingRightNow = 'room'
                    pass
                case "TIL" | "SPR" | "ITM" :
                    currentIndex = lineArguments[-1]
                    print(f"Found image \"{currentIndex}\"")
                    readingRightNow = 'tile'
                    while currentIndex in parsedData['tiles']:
                        currentIndex += '_1'
                        print("Duplicate found! Renaming to {}")
                    parsedData['tiles'][currentIndex] = {'name': currentIndex, 'pixels': []}
                    currentIndent = parsedData['tiles'][currentIndex]

    # print(parsedData)

    with open('output/data.txt', 'a') as out:
        out.write(str(parsedData))
    return parsedData

                    


def exportImagefromBitsyPixels(pixels, pallete, name):
    localPixels = copy.deepcopy(pixels)
    for lineOfPixels in range(len(pixels)):
        for idxPixel in range(len(pixels[lineOfPixels])):
            # print(f"Rearraging color no.{pixels[lineOfPixels][idxPixel]-1} to export {name}")
            if pixels[lineOfPixels][idxPixel] < len(pallete):
                localPixels[lineOfPixels][idxPixel] = pallete[pixels[lineOfPixels][idxPixel]]
            else:
                localPixels[lineOfPixels][idxPixel] = pallete[0]
            
            

    fixedLineLength = len(localPixels[0])
    for lineOfPixels in localPixels:

        if len(lineOfPixels) == 0:
            localPixels.pop(localPixels.index(lineOfPixels))
            continue
        while len(lineOfPixels) != fixedLineLength:
            print(lineOfPixels)
            if len(lineOfPixels) < fixedLineLength:
                lineOfPixels.append(lineOfPixels[0])
            elif len(lineOfPixels) > fixedLineLength:
                lineOfPixels.pop(-1)

    array = np.array(localPixels, dtype=np.uint8)


    image = Image.fromarray(array)

    if '/.png' in f'/{name}.png':
        name = 'untitled'
    while os.path.isfile(f'output/images/{name}.png'):
        name += '_1'
        print("File already exists!")

    print()
    image.save(f'output/images/{name}.png')
    
    

def batchExportImages(data:dict):

    for palleteIdx in data['palletes'].keys():
        Path("output/images/"+palleteIdx+"/").mkdir(parents=True, exist_ok=True)
    
    for tileName, tileData in data['tiles'].items():
        for palleteIdx, palleteColors in data['palletes'].items(): # add 
            print(f'Init exporting tile {tileData["name"]} ({tileName}) using pallete {palleteIdx}')
            print(tileData)
            exportImagefromBitsyPixels(tileData['pixels'], palleteColors, f'{palleteIdx}/{tileData["name"]}')