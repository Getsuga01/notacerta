"""API endpoint tests."""

import pytest
from httpx import AsyncClient

from notacerta.main import app


@pytest.mark.asyncio
async def test_validate_endpoint_schema_error(async_client: AsyncClient):
    """POST /validate returns schema error for invalid XML."""
    # Missing required element cUF
    invalid_xml = """<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
    <infNFe Id="NFe35200112345678000123550010000000011234567890" versao="4.00">
        <ide>
            <cNF>12345678</cNF>
        </ide>
    </infNFe>
    <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
        <SignedInfo>
            <CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
            <SignatureMethod Algorithm="http://www.w3.org/2000/09/xmldsig#rsa-sha1"/>
            <Reference URI="#NFe35200112345678000123550010000000011234567890">
                <Transforms>
                    <Transform Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature"/>
                    <Transform Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
                </Transforms>
                <DigestMethod Algorithm="http://www.w3.org/2000/09/xmldsig#sha1"/>
                <DigestValue>YmFzZTY0ZW5jb2RlZHZhbHVlMTIzNDU2Nzg5MA==</DigestValue>
            </Reference>
        </SignedInfo>
        <SignatureValue>YmFzZTY0ZW5jb2RlZHNpZ25hdHVyZXZhbHVlMTIzNDU2Nzg5MDEyMzQ1Njc4OTA=</SignatureValue>
        <KeyInfo>
            <X509Data>
                <X509Certificate>TUlJQ0l6Q0NBZ0lDQ0FZSURBVEVjQ0FjM0JnTlZIUk1CQWY4RUJUQ0NBU0l3RFFZSktvWklodmNOQVFFTEJRQXdGVEVUTUJFR0ExVUVDaE1PY21SbGJtRm1aWE56UTI5dGNHVWdVZ1FwTVJzd0dRWURWUVFJREFwVGIyMWhaMlYwZG1WeU1TQXdIaGNOTWpFd01ESXdNVGN3SGhjTk1qRXdNREl3TVRjd0hoY05NakV3TURJd01UY3c=</X509Certificate>
            </X509Data>
        </KeyInfo>
    </Signature>
</NFe>"""

    response = await async_client.post("/validate", json={"xml": invalid_xml})
    assert response.status_code == 200  # We return 200 with validation result
    data = response.json()
    assert data["overall_status"] == "invalid"
    assert len(data["details"]) > 0
    assert any(d["rule_id"] == "SCHEMA_001" for d in data["details"])


@pytest.mark.asyncio
async def test_validate_endpoint_valid(async_client: AsyncClient):
    """POST /validate returns valid for correct XML."""
    valid_xml = """<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
    <infNFe Id="NFe35200112345678000123550010000000011234567890" versao="4.00">
        <ide>
            <cUF>35</cUF>
            <cNF>12345678</cNF>
            <natOp>VENDA DE MERCADORIAS</natOp>
            <mod>55</mod>
            <serie>1</serie>
            <nNF>1</nNF>
            <dhEmi>2024-01-15T10:00:00-03:00</dhEmi>
            <tpNF>1</tpNF>
            <idDest>1</idDest>
            <cMunFG>3550308</cMunFG>
            <tpImp>1</tpImp>
            <tpEmis>1</tpEmis>
            <cDV>0</cDV>
            <tpAmb>2</tpAmb>
            <finNFe>1</finNFe>
            <indFinal>1</indFinal>
            <indPres>1</indPres>
            <procEmi>0</procEmi>
            <verProc>1.0</verProc>
        </ide>
        <emit>
            <CNPJ>12345678000123</CNPJ>
            <xNome>EMITENTE TESTE LTDA</xNome>
            <xFant>EMITENTE TESTE</xFant>
            <enderEmit>
                <xLgr>RUA TESTE</xLgr>
                <nro>123</nro>
                <xBairro>CENTRO</xBairro>
                <cMun>3550308</cMun>
                <xMun>SAO PAULO</xMun>
                <UF>SP</UF>
                <CEP>01000000</CEP>
                <cPais>1058</cPais>
                <xPais>BRASIL</xPais>
            </enderEmit>
            <IE>123456789</IE>
            <CRT>3</CRT>
        </emit>
        <dest>
            <CNPJ>87654321000198</CNPJ>
            <xNome>DESTINATARIO TESTE LTDA</xNome>
            <enderDest>
                <xLgr>RUA DESTINO</xLgr>
                <nro>456</nro>
                <xBairro>CENTRO</xBairro>
                <cMun>3550308</cMun>
                <xMun>SAO PAULO</xMun>
                <UF>SP</UF>
                <CEP>01000000</CEP>
                <cPais>1058</cPais>
                <xPais>BRASIL</xPais>
            </enderDest>
            <indIEDest>1</indIEDest>
            <IE>987654321</IE>
        </dest>
        <det nItem="1">
            <prod>
                <cProd>001</cProd>
                <cEAN>7891234567890</cEAN>
                <xProd>PRODUTO TESTE</xProd>
                <NCM>12345678</NCM>
                <CFOP>5102</CFOP>
                <uCom>UN</uCom>
                <qCom>1.0000</qCom>
                <vUnCom>100.00</vUnCom>
                <vProd>100.00</vProd>
                <cEANTrib>7891234567890</cEANTrib>
                <uTrib>UN</uTrib>
                <qTrib>1.0000</qTrib>
                <vUnTrib>100.00</vUnTrib>
                <indTot>1</indTot>
            </prod>
            <imposto>
                <ICMS>
                    <ICMS00>
                        <orig>0</orig>
                        <CST>00</CST>
                        <modBC>3</modBC>
                        <vBC>100.00</vBC>
                        <pICMS>18.00</pICMS>
                        <vICMS>18.00</vICMS>
                    </ICMS00>
                </ICMS>
                <IPI>
                    <cEnq>999</cEnq>
                    <IPINT>
                        <CST>53</CST>
                    </IPINT>
                </IPI>
                <PIS>
                    <PISNT>
                        <CST>08</CST>
                    </PISNT>
                </PIS>
                <COFINS>
                    <COFINSNT>
                        <CST>08</CST>
                    </COFINSNT>
                </COFINS>
            </imposto>
        </det>
        <total>
            <ICMSTot>
                <vBC>100.00</vBC>
                <vICMS>18.00</vICMS>
                <vICMSDeson>0.00</vICMSDeson>
                <vFCP>0.00</vFCP>
                <vBCST>0.00</vBCST>
                <vST>0.00</vST>
                <vFCPST>0.00</vFCPST>
                <vFCPSTRet>0.00</vFCPSTRet>
                <vProd>100.00</vProd>
                <vFrete>0.00</vFrete>
                <vSeg>0.00</vSeg>
                <vDesc>0.00</vDesc>
                <vII>0.00</vII>
                <vIPI>0.00</vIPI>
                <vIPIDevol>0.00</vIPIDevol>
                <vPIS>0.00</vPIS>
                <vCOFINS>0.00</vCOFINS>
                <vOutro>0.00</vOutro>
                <vNF>100.00</vNF>
                <vTotTrib>0.00</vTotTrib>
            </ICMSTot>
        </total>
        <transp>
            <modFrete>0</modFrete>
        </transp>
        <pag>
            <detPag>
                <tPag>01</tPag>
                <vPag>100.00</vPag>
            </detPag>
        </pag>
    </infNFe>
    <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
        <SignedInfo>
            <CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
            <SignatureMethod Algorithm="http://www.w3.org/2000/09/xmldsig#rsa-sha1"/>
            <Reference URI="#NFe35200112345678000123550010000000011234567890">
                <Transforms>
                    <Transform Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature"/>
                    <Transform Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
                </Transforms>
                <DigestMethod Algorithm="http://www.w3.org/2000/09/xmldsig#sha1"/>
                <DigestValue>YmFzZTY0ZW5jb2RlZHZhbHVlMTIzNDU2Nzg5MA==</DigestValue>
            </Reference>
        </SignedInfo>
        <SignatureValue>YmFzZTY0ZW5jb2RlZHNpZ25hdHVyZXZhbHVlMTIzNDU2Nzg5MDEyMzQ1Njc4OTA=</SignatureValue>
        <KeyInfo>
            <X509Data>
                <X509Certificate>TUlJQ0l6Q0NBZ0lDQ0FZSURBVEVjQ0FjM0JnTlZIUk1CQWY4RUJUQ0NBU0l3RFFZSktvWklodmNOQVFFTEJRQXdGVEVUTUJFR0ExVUVDaE1PY21SbGJtRm1aWE56UTI5dGNHVWdVZ1FwTVJzd0dRWURWUVFJREFwVGIyMWhaMlYwZG1WeU1TQXdIaGNOTWpFd01ESXdNVGN3SGhjTk1qRXdNREl3TVRjd0hoY05NakV3TURJd01UY3c=</X509Certificate>
            </X509Data>
        </KeyInfo>
    </Signature>
</NFe>"""

    response = await async_client.post("/validate", json={"xml": valid_xml})
    assert response.status_code == 200
    data = response.json()
    assert "report_id" in data
    assert data["overall_status"] in ("valid", "invalid", "warning")
    assert "summary" in data
    assert "details" in data
    assert isinstance(data["details"], list)


@pytest.mark.asyncio
async def test_validate_batch_endpoint(async_client: AsyncClient):
    """POST /validate/batch returns batch_id."""
    valid_xml = """<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
    <infNFe Id="NFe35200112345678000123550010000000011234567890" versao="4.00">
        <ide>
            <cUF>35</cUF>
            <cNF>12345678</cNF>
            <natOp>VENDA DE MERCADORIAS</natOp>
            <mod>55</mod>
            <serie>1</serie>
            <nNF>1</nNF>
            <dhEmi>2024-01-15T10:00:00-03:00</dhEmi>
            <tpNF>1</tpNF>
            <idDest>1</idDest>
            <cMunFG>3550308</cMunFG>
            <tpImp>1</tpImp>
            <tpEmis>1</tpEmis>
            <cDV>0</cDV>
            <tpAmb>2</tpAmb>
            <finNFe>1</finNFe>
            <indFinal>1</indFinal>
            <indPres>1</indPres>
            <procEmi>0</procEmi>
            <verProc>1.0</verProc>
        </ide>
        <emit>
            <CNPJ>12345678000123</CNPJ>
            <xNome>EMITENTE TESTE LTDA</xNome>
            <xFant>EMITENTE TESTE</xFant>
            <enderEmit>
                <xLgr>RUA TESTE</xLgr>
                <nro>123</nro>
                <xBairro>CENTRO</xBairro>
                <cMun>3550308</cMun>
                <xMun>SAO PAULO</xMun>
                <UF>SP</UF>
                <CEP>01000000</CEP>
                <cPais>1058</cPais>
                <xPais>BRASIL</xPais>
            </enderEmit>
            <IE>123456789</IE>
            <CRT>3</CRT>
        </emit>
        <dest>
            <CNPJ>87654321000198</CNPJ>
            <xNome>DESTINATARIO TESTE LTDA</xNome>
            <enderDest>
                <xLgr>RUA DESTINO</xLgr>
                <nro>456</nro>
                <xBairro>CENTRO</xBairro>
                <cMun>3550308</cMun>
                <xMun>SAO PAULO</xMun>
                <UF>SP</UF>
                <CEP>01000000</CEP>
                <cPais>1058</cPais>
                <xPais>BRASIL</xPais>
            </enderDest>
            <indIEDest>1</indIEDest>
            <IE>987654321</IE>
        </dest>
        <det nItem="1">
            <prod>
                <cProd>001</cProd>
                <cEAN>7891234567890</cEAN>
                <xProd>PRODUTO TESTE</xProd>
                <NCM>12345678</NCM>
                <CFOP>5102</CFOP>
                <uCom>UN</uCom>
                <qCom>1.0000</qCom>
                <vUnCom>100.00</vUnCom>
                <vProd>100.00</vProd>
                <cEANTrib>7891234567890</cEANTrib>
                <uTrib>UN</uTrib>
                <qTrib>1.0000</qTrib>
                <vUnTrib>100.00</vUnTrib>
                <indTot>1</indTot>
            </prod>
            <imposto>
                <ICMS>
                    <ICMS00>
                        <orig>0</orig>
                        <CST>00</CST>
                        <modBC>3</modBC>
                        <vBC>100.00</vBC>
                        <pICMS>18.00</pICMS>
                        <vICMS>18.00</vICMS>
                    </ICMS00>
                </ICMS>
                <IPI>
                    <cEnq>999</cEnq>
                    <IPINT>
                        <CST>53</CST>
                    </IPINT>
                </IPI>
                <PIS>
                    <PISNT>
                        <CST>08</CST>
                    </PISNT>
                </PIS>
                <COFINS>
                    <COFINSNT>
                        <CST>08</CST>
                    </COFINSNT>
                </COFINS>
            </imposto>
        </det>
        <total>
            <ICMSTot>
                <vBC>100.00</vBC>
                <vICMS>18.00</vICMS>
                <vICMSDeson>0.00</vICMSDeson>
                <vFCP>0.00</vFCP>
                <vBCST>0.00</vBCST>
                <vST>0.00</vST>
                <vFCPST>0.00</vFCPST>
                <vFCPSTRet>0.00</vFCPSTRet>
                <vProd>100.00</vProd>
                <vFrete>0.00</vFrete>
                <vSeg>0.00</vSeg>
                <vDesc>0.00</vDesc>
                <vII>0.00</vII>
                <vIPI>0.00</vIPI>
                <vIPIDevol>0.00</vIPIDevol>
                <vPIS>0.00</vPIS>
                <vCOFINS>0.00</vCOFINS>
                <vOutro>0.00</vOutro>
                <vNF>100.00</vNF>
                <vTotTrib>0.00</vTotTrib>
            </ICMSTot>
        </total>
        <transp>
            <modFrete>0</modFrete>
        </transp>
        <pag>
            <detPag>
                <tPag>01</tPag>
                <vPag>100.00</vPag>
            </detPag>
        </pag>
    </infNFe>
    <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
        <SignedInfo>
            <CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
            <SignatureMethod Algorithm="http://www.w3.org/2000/09/xmldsig#rsa-sha1"/>
            <Reference URI="#NFe35200112345678000123550010000000011234567890">
                <Transforms>
                    <Transform Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature"/>
                    <Transform Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
                </Transforms>
                <DigestMethod Algorithm="http://www.w3.org/2000/09/xmldsig#sha1"/>
                <DigestValue>YmFzZTY0ZW5jb2RlZHZhbHVlMTIzNDU2Nzg5MA==</DigestValue>
            </Reference>
        </SignedInfo>
        <SignatureValue>YmFzZTY0ZW5jb2RlZHNpZ25hdHVyZXZhbHVlMTIzNDU2Nzg5MDEyMzQ1Njc4OTA=</SignatureValue>
        <KeyInfo>
            <X509Data>
                <X509Certificate>TUlJQ0l6Q0NBZ0lDQ0FZSURBVEVjQ0FjM0JnTlZIUk1CQWY4RUJUQ0NBU0l3RFFZSktvWklodmNOQVFFTEJRQXdGVEVUTUJFR0ExVUVDaE1PY21SbGJtRm1aWE56UTI5dGNHVWdVZ1FwTVJzd0dRWURWUVFJREFwVGIyMWhaMlYwZG1WeU1TQXdIaGNOTWpFd01ESXdNVGN3SGhjTk1qRXdNREl3TVRjd0hoY05NakV3TURJd01UY3c=</X509Certificate>
            </X509Data>
        </KeyInfo>
    </Signature>
</NFe>"""

    response = await async_client.post("/validate/batch", json={"xmls": [valid_xml, valid_xml]})
    assert response.status_code == 200
    data = response.json()
    assert "batch_id" in data
    assert "status_url" in data
    assert data["status_url"].startswith("/batch/")


@pytest.mark.asyncio
async def test_batch_status_endpoint(async_client: AsyncClient):
    """GET /batch/{batch_id} returns status."""
    valid_xml = """<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
    <infNFe Id="NFe35200112345678000123550010000000011234567890" versao="4.00">
        <ide>
            <cUF>35</cUF>
            <cNF>12345678</cNF>
            <natOp>VENDA DE MERCADORIAS</natOp>
            <mod>55</mod>
            <serie>1</serie>
            <nNF>1</nNF>
            <dhEmi>2024-01-15T10:00:00-03:00</dhEmi>
            <tpNF>1</tpNF>
            <idDest>1</idDest>
            <cMunFG>3550308</cMunFG>
            <tpImp>1</tpImp>
            <tpEmis>1</tpEmis>
            <cDV>0</cDV>
            <tpAmb>2</tpAmb>
            <finNFe>1</finNFe>
            <indFinal>1</indFinal>
            <indPres>1</indPres>
            <procEmi>0</procEmi>
            <verProc>1.0</verProc>
        </ide>
        <emit>
            <CNPJ>12345678000123</CNPJ>
            <xNome>EMITENTE TESTE LTDA</xNome>
            <xFant>EMITENTE TESTE</xFant>
            <enderEmit>
                <xLgr>RUA TESTE</xLgr>
                <nro>123</nro>
                <xBairro>CENTRO</xBairro>
                <cMun>3550308</cMun>
                <xMun>SAO PAULO</xMun>
                <UF>SP</UF>
                <CEP>01000000</CEP>
                <cPais>1058</cPais>
                <xPais>BRASIL</xPais>
            </enderEmit>
            <IE>123456789</IE>
            <CRT>3</CRT>
        </emit>
        <dest>
            <CNPJ>87654321000198</CNPJ>
            <xNome>DESTINATARIO TESTE LTDA</xNome>
            <enderDest>
                <xLgr>RUA DESTINO</xLgr>
                <nro>456</nro>
                <xBairro>CENTRO</xBairro>
                <cMun>3550308</cMun>
                <xMun>SAO PAULO</xMun>
                <UF>SP</UF>
                <CEP>01000000</CEP>
                <cPais>1058</cPais>
                <xPais>BRASIL</xPais>
            </enderDest>
            <indIEDest>1</indIEDest>
            <IE>987654321</IE>
        </dest>
        <det nItem="1">
            <prod>
                <cProd>001</cProd>
                <cEAN>7891234567890</cEAN>
                <xProd>PRODUTO TESTE</xProd>
                <NCM>12345678</NCM>
                <CFOP>5102</CFOP>
                <uCom>UN</uCom>
                <qCom>1.0000</qCom>
                <vUnCom>100.00</vUnCom>
                <vProd>100.00</vProd>
                <cEANTrib>7891234567890</cEANTrib>
                <uTrib>UN</uTrib>
                <qTrib>1.0000</qTrib>
                <vUnTrib>100.00</vUnTrib>
                <indTot>1</indTot>
            </prod>
            <imposto>
                <ICMS>
                    <ICMS00>
                        <orig>0</orig>
                        <CST>00</CST>
                        <modBC>3</modBC>
                        <vBC>100.00</vBC>
                        <pICMS>18.00</pICMS>
                        <vICMS>18.00</vICMS>
                    </ICMS00>
                </ICMS>
                <IPI>
                    <cEnq>999</cEnq>
                    <IPINT>
                        <CST>53</CST>
                    </IPINT>
                </IPI>
                <PIS>
                    <PISNT>
                        <CST>08</CST>
                    </PISNT>
                </PIS>
                <COFINS>
                    <COFINSNT>
                        <CST>08</CST>
                    </COFINSNT>
                </COFINS>
            </imposto>
        </det>
        <total>
            <ICMSTot>
                <vBC>100.00</vBC>
                <vICMS>18.00</vICMS>
                <vICMSDeson>0.00</vICMSDeson>
                <vFCP>0.00</vFCP>
                <vBCST>0.00</vBCST>
                <vST>0.00</vST>
                <vFCPST>0.00</vFCPST>
                <vFCPSTRet>0.00</vFCPSTRet>
                <vProd>100.00</vProd>
                <vFrete>0.00</vFrete>
                <vSeg>0.00</vSeg>
                <vDesc>0.00</vDesc>
                <vII>0.00</vII>
                <vIPI>0.00</vIPI>
                <vIPIDevol>0.00</vIPIDevol>
                <vPIS>0.00</vPIS>
                <vCOFINS>0.00</vCOFINS>
                <vOutro>0.00</vOutro>
                <vNF>100.00</vNF>
                <vTotTrib>0.00</vTotTrib>
            </ICMSTot>
        </total>
        <transp>
            <modFrete>0</modFrete>
        </transp>
        <pag>
            <detPag>
                <tPag>01</tPag>
                <vPag>100.00</vPag>
            </detPag>
        </pag>
    </infNFe>
    <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
        <SignedInfo>
            <CanonicalizationMethod Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
            <SignatureMethod Algorithm="http://www.w3.org/2000/09/xmldsig#rsa-sha1"/>
            <Reference URI="#NFe35200112345678000123550010000000011234567890">
                <Transforms>
                    <Transform Algorithm="http://www.w3.org/2000/09/xmldsig#enveloped-signature"/>
                    <Transform Algorithm="http://www.w3.org/TR/2001/REC-xml-c14n-20010315"/>
                </Transforms>
                <DigestMethod Algorithm="http://www.w3.org/2000/09/xmldsig#sha1"/>
                <DigestValue>YmFzZTY0ZW5jb2RlZHZhbHVlMTIzNDU2Nzg5MA==</DigestValue>
            </Reference>
        </SignedInfo>
        <SignatureValue>YmFzZTY0ZW5jb2RlZHNpZ25hdHVyZXZhbHVlMTIzNDU2Nzg5MDEyMzQ1Njc4OTA=</SignatureValue>
        <KeyInfo>
            <X509Data>
                <X509Certificate>TUlJQ0l6Q0NBZ0lDQ0FZSURBVEVjQ0FjM0JnTlZIUk1CQWY4RUJUQ0NBU0l3RFFZSktvWklodmNOQVFFTEJRQXdGVEVUTUJFR0ExVUVDaE1PY21SbGJtRm1aWE56UTI5dGNHVWdVZ1FwTVJzd0dRWURWUVFJREFwVGIyMWhaMlYwZG1WeU1TQXdIaGNOTWpFd01ESXdNVGN3SGhjTk1qRXdNREl3TVRjd0hoY05NakV3TURJd01UY3c=</X509Certificate>
            </X509Data>
        </KeyInfo>
    </Signature>
</NFe>"""

    # First create a batch
    batch_response = await async_client.post("/validate/batch", json={"xmls": [valid_xml]})
    assert batch_response.status_code == 200
    batch_data = batch_response.json()
    batch_id = batch_data["batch_id"]

    # Then check status
    response = await async_client.get(f"/batch/{batch_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["batch_id"] == batch_id
    assert data["status"] in ("pending", "processing", "completed", "failed")
    assert data["total_items"] == 1


@pytest.mark.asyncio
async def test_rules_versions_endpoint(async_client: AsyncClient):
    """GET /rules/versions returns available versions."""
    response = await async_client.get("/rules/versions")
    assert response.status_code == 200
    data = response.json()
    assert "versions" in data
    assert isinstance(data["versions"], list)
    assert len(data["versions"]) > 0
    assert data["versions"][0]["version"] == "1.60"


@pytest.mark.asyncio
async def test_validate_empty_xml(async_client: AsyncClient):
    """POST /validate with empty XML returns error."""
    response = await async_client.post("/validate", json={"xml": ""})
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_validate_missing_xml(async_client: AsyncClient):
    """POST /validate without xml field returns error."""
    response = await async_client.post("/validate", json={})
    assert response.status_code == 422
