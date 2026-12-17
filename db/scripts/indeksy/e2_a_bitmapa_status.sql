CREATE INDEX ix_pz_lek_data ON PozycjaZamowienia (LekID, DataDostarczenia, ID);
CREATE INDEX ix_ps_lek_sprz_ilosc ON PozycjaSprzedazy (LekID, SprzedazID, Ilosc);
CREATE INDEX ix_pz_nr_kodu ON PozycjaZamowienia (TO_NUMBER(SUBSTR(KodPozycji, 3)));

CREATE BITMAP INDEX bx_zam_status ON Zamowienie (Status);
CREATE INDEX ix_pz_zam ON PozycjaZamowienia (ZamowienieID);
