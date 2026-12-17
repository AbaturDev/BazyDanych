CREATE BITMAP INDEX bx_pz_lek ON PozycjaZamowienia (LekID);

CREATE INDEX ix_ps_lek_sprz_ilosc ON PozycjaSprzedazy (LekID, SprzedazID, Ilosc);

CREATE INDEX ix_pz_nr_kodu ON PozycjaZamowienia (TO_NUMBER(SUBSTR(KodPozycji, 3)));
