#!/usr/bin/env python3
"""
NABRE (one JSON per book: {"chapters": [{"verses": [{"verse", "text"}]}]}) -> one JSON per book, in our format.

  convert_nabre.py IN OUT

The text is copyright Confraternity of Christian Doctrine and is NOT in this repository: bring your own copy,
lawfully obtained.
"""
import json
import os
import sys

# Configuration for input/output directories
INPUT_DIR = sys.argv[1] if len(sys.argv) > 1 else "./nabre"
OUTPUT_DIR = sys.argv[2] if len(sys.argv) > 2 else "./output_nabre"

# Mapping of input filenames to output filenames
FILE_MAPPING = {
    "1Chronicles.json": "1ch.nabre.json",
    "1Corinthians.json": "1co.nabre.json",
    "1John.json": "1jo.nabre.json",
    "1Kings.json": "1ki.nabre.json",
    "1Maccabees.json": "1ma.nabre.json",
    "1Peter.json": "1pe.nabre.json",
    "1Samuel.json": "1sa.nabre.json",
    "1Thessalonians.json": "1th.nabre.json",
    "1Timothy.json": "1ti.nabre.json",
    "2Chronicles.json": "2ch.nabre.json",
    "2Corinthians.json": "2co.nabre.json",
    "2John.json": "2jo.nabre.json",
    "2Kings.json": "2ki.nabre.json",
    "2Maccabees.json": "2ma.nabre.json",
    "2Peter.json": "2pe.nabre.json",
    "2Samuel.json": "2sa.nabre.json",
    "2Thessalonians.json": "2th.nabre.json",
    "2Timothy.json": "2ti.nabre.json",
    "3John.json": "3jo.nabre.json",
    "Acts.json": "act.nabre.json",
    "Amos.json": "amo.nabre.json",
    "Baruch.json": "bar.nabre.json",
    "Colossians.json": "col.nabre.json",
    "Daniel.json": "dan.nabre.json",
    "Deuteronomy.json": "deu.nabre.json",
    "Ecclesiastes.json": "ecc.nabre.json",
    "Ephesians.json": "eph.nabre.json",
    "Esther.json": "est.nabre.json",
    "Exodus.json": "exo.nabre.json",
    "Ezekiel.json": "eze.nabre.json",
    "Ezra.json": "ezr.nabre.json",
    "Galatians.json": "gal.nabre.json",
    "Genesis.json": "gen.nabre.json",
    "Habakkuk.json": "hab.nabre.json",
    "Haggai.json": "hag.nabre.json",
    "Hebrews.json": "heb.nabre.json",
    "Hosea.json": "hos.nabre.json",
    "Isaiah.json": "isa.nabre.json",
    "James.json": "jam.nabre.json",
    "Jeremiah.json": "jer.nabre.json",
    "Job.json": "job.nabre.json",
    "Joel.json": "joe.nabre.json",
    "John.json": "joh.nabre.json",
    "Jonah.json": "jon.nabre.json",
    "Joshua.json": "jos.nabre.json",
    "Jude.json": "jud.nabre.json",
    "Judges.json": "jdg.nabre.json",
    "Judith.json": "jdt.nabre.json",
    "Lamentations.json": "lam.nabre.json",
    "Leviticus.json": "lev.nabre.json",
    "Luke.json": "luk.nabre.json",
    "Malachi.json": "mal.nabre.json",
    "Mark.json": "mar.nabre.json",
    "Matthew.json": "mat.nabre.json",
    "Micah.json": "mic.nabre.json",
    "Nahum.json": "nah.nabre.json",
    "Nehemiah.json": "neh.nabre.json",
    "Numbers.json": "num.nabre.json",
    "Obadiah.json": "oba.nabre.json",
    "Philemon.json": "phm.nabre.json",
    "Philippians.json": "phi.nabre.json",
    "Proverbs.json": "pro.nabre.json",
    "Psalms.json": "psa.nabre.json",
    "Revelation.json": "rev.nabre.json",
    "Romans.json": "rom.nabre.json",
    "Ruth.json": "rut.nabre.json",
    "Sirach.json": "sir.nabre.json",
    "SongofSongs.json": "sol.nabre.json",
    "Titus.json": "tit.nabre.json",
    "Tobit.json": "tob.nabre.json",
    "Wisdom.json": "wis.nabre.json",
    "Zechariah.json": "zec.nabre.json",
    "Zephaniah.json": "zep.nabre.json"
}

def transform_chronicles(input_file, output_file):
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract the book abbreviation from output filename
        doc_id = os.path.basename(output_file).replace('.nabre.json', '')
        
        output_data = {
            "docId": doc_id,
            "version": "nabre",
            "units": []
        }
        
        unit_counter = 1
        
        for chapter_data in data.get("chapters", []):
            output_data["units"].append({
                "id": f"{doc_id}.{unit_counter}",
                "type": "chapter",
                "text": f"Chapitre {unit_counter}"
            })
            
            for verse_data in chapter_data.get("verses", []):
                output_data["units"].append({
                    "id": f"{doc_id}.{unit_counter}.{verse_data['verse']}",
                    "type": "verse",
                    "num": verse_data["verse"],
                    "text": verse_data["text"]
                })
            
            unit_counter += 1
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception as e:
        print(f"Error processing {input_file}: {e}")
        return False

def main():
    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    processed = 0
    failed = 0
    
    for input_name, output_name in FILE_MAPPING.items():
        input_path = os.path.join(INPUT_DIR, input_name)
        output_path = os.path.join(OUTPUT_DIR, output_name)
        
        if os.path.exists(input_path):
            if transform_chronicles(input_path, output_path):
                print(f"Processed: {input_name} -> {output_name}")
                processed += 1
            else:
                failed += 1
        else:
            print(f"Input file not found: {input_name}")
            failed += 1
            
    print(f"\nConversion complete. Processed: {processed}, Failed: {failed}")

if __name__ == "__main__":
    main()
