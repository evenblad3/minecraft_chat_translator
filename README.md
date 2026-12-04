# Minecraft Chat Translator

No more lanugage barriers!
A very simple chat translator built on top of [minescipt](https://github.com/maxuser0/minescript).


## Installation
1. Install [Python](https://www.python.org/downloads).

2. Get [Minescript from modrinth.com](https://modrinth.com/mod/minescript). (Download [Fabric API](https://modrinth.com/mod/fabric-api) if you use Fabric)

3. Start Minecraft and go to `.minecraft/minescript` folder, change the python path in `config.txt` to where it is installed in your PC.

4. Download and paste `translate.py` and `say.py` inside `minescript` folder.


## How To Use

- Type `\translate` in chat, it will automatically start translating everything in English.

- Type `\say <lang_code> <your message>`
  - Example:
    - `\say ru hello bro` (russian)
    - `\say tr hello bro` (turkish)
    - `\say hi hello bro` (hindi)
    
  - *Brotip: [refer ISO 639-1 for more language codes](https://en.wikipedia.org/wiki/List_of_ISO_639_language_codes)*.