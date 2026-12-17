CREATE INDEX ix_pz_lek_data ON PozycjaZamowienia (LekID, DataDostarczenia, ID);

CREATE INDEX ix_ps_lek_sprz_ilosc ON PozycjaSprzedazy (LekID, SprzedazID, Ilosc);

CREATE INDEX ix_pz_nr_kodu ON PozycjaZamowienia (TO_NUMBER(SUBSTR(KodPozycji, 3)));

CREATE BITMAP INDEX bjx_pz_status ON PozycjaZamowienia (Zamowienie.Status)
    FROM  PozycjaZamowienia, Zamowienie
    WHERE PozycjaZamowienia.ZamowienieID = Zamowienie.ID;
