

from utils import bitsyReader

pixels = [
    [(54,54,54),(232,23,93),(71,71,71),(168,167,167)],
    [(54,54,54),(232,23,93),(71,71,71),(168,167,167)],
    [(54,54,54),(232,23,93),(71,71,71),(168,167,167)],
    [(54,54,54),(232,23,93),(71,71,71),(168,167,167)],
    [(54,54,54),(232,23,93),(71,71,71),(168,167,167)],
          ]



# pixels2Image(pixels, 'teste.png')


def main():
    data = bitsyReader.readContent(bitsyReader.loadHtml(input('html: ')))
    bitsyReader.batchExportImages(data)

if __name__ == '__main__':
    main()