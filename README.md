
# 📚 Biblioteka (Flask + REST, bez SQL)

Prosta aplikacja do katalogowania książek z formularzami (WTForms) oraz API REST.
**Bez użycia SQL** – dane są przechowywane w lokalnym pliku `data.json`.

## Wymagania
- Python 3.10+
- Systemowe narzędzia do kompilacji nie są potrzebne (czyste Pythonowe pakiety).

## Instalacja
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Uruchomienie
```bash
python app.py
```

Aplikacja wystartuje pod adresem: http://127.0.0.1:5000/

## Funkcjonalności (HTML)
- Lista książek
- Dodawanie nowych pozycji
- Edycja i usuwanie istniejących pozycji

## API REST
- `GET /api/books` – lista książek
- `POST /api/books` – utworzenie książki (JSON: title, author, year?, read?)
- `GET /api/books/<id>` – szczegóły książki
- `PUT /api/books/<id>` – aktualizacja książki (JSON)
- `DELETE /api/books/<id>` – usunięcie książki

### Przykłady (curl)
```bash
curl -X POST http://127.0.0.1:5000/api/books \
     -H "Content-Type: application/json" \
     -d '{"title":"Pan Tadeusz","author":"A. Mickiewicz","year":1834,"read":true}'

curl http://127.0.0.1:5000/api/books

curl -X PUT http://127.0.0.1:5000/api/books/1 \
     -H "Content-Type: application/json" \
     -d '{"read": false}'

curl -X DELETE http://127.0.0.1:5000/api/books/1
```

## Dane
- Plik `data.json` jest tworzony automatycznie przy pierwszym uruchomieniu.
- Struktura pliku:
  ```json
  {
    "next_id": 1,
    "books": []
  }
  ```

## Styl i PEP8
- Kod jest krótki i czytelny, z typami (type hints) w kluczowych miejscach.
- Możesz uruchomić `flake8`/`ruff` według preferencji, ale nie są wymagane.

---
Miłej pracy i powodzenia! 🎉
