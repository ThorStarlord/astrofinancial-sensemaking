"""Supplemental nominal household disposable-income context, not a fitted link."""
import json
from acquire import sgs
def main():
    items={}
    for code,label in [("29029","broad disposable income, rolling 12 months"),("29030","restricted disposable income, rolling 12 months")]:
        items[code]={"label":label,"units":"nominal BRL million, rolling 12-month total at quarter end",**sgs(code)}
    print("INCOME_RESULT "+json.dumps(items,sort_keys=True,separators=(",",":")))
if __name__=="__main__": main()
