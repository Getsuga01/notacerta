"""Schema validator tests."""

import pytest

from notacerta.validators.schema_validator import SchemaValidator


class TestSchemaValidator:
    """Tests for SchemaValidator."""

    @pytest.fixture
    def validator(self) -> SchemaValidator:
        """Create a schema validator instance."""
        return SchemaValidator("schemas/nfe_v4.00.xsd")

    def test_valid_nfe_xml_passes(self, validator: SchemaValidator):
        """Test that valid NF-e XML passes validation."""
        # Minimal valid NF-e XML structure with NFe as root (per schema)
        # Signature is required after infNFe per the schema
        valid_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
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
                <X509Certificate>TUlJQ0l6Q0NBZ0lDQ0FZSURBVEVjQ0FjM0JnTlZIUk1CQWY4RUJUQ0NBU0l3RFFZSktvWklodmNOQVFFTEJRQXdGVEVUTUJFR0ExVUVDaE1PY21SbGJtRm1aWE56UTI5dGNHVWdVZ1FwTVJzd0dRWURWUVFJREFwVGIyMWhaMlYwZG1WeU1TQXdIaGNOTWpFd01ESXdNVGN3SGhjTk1qRXdNREl3TVRjd0hoY05NakV3TURJd01UY3dIaGNNakl3TVRJeE1UY3c=</X509Certificate>
            </X509Data>
        </KeyInfo>
    </Signature>
</NFe>"""
        result = validator.validate_xml(valid_xml)
        assert result.valid is True
        assert len(result.errors) == 0

    def test_malformed_xml_returns_errors_with_line_col(self, validator: SchemaValidator):
        """Test that malformed XML returns errors with line/column information."""
        # Missing required element cUF
        invalid_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
    <infNFe Id="NFe35200112345678000123550010000000011234567890" versao="4.00">
        <ide>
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
        result = validator.validate_xml(invalid_xml)
        assert result.valid is False
        assert len(result.errors) > 0
        # Check that errors have line and column
        for error in result.errors:
            assert error.line is not None
            assert error.column is not None
            assert error.message is not None

    def test_well_formed_but_invalid_xml_structure(self, validator: SchemaValidator):
        """Test that well-formed but structurally invalid XML fails."""
        # Invalid element order
        invalid_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
<NFe xmlns="http://www.portalfiscal.inf.br/nfe">
    <infNFe Id="NFe35200112345678000123550010000000011234567890" versao="4.00">
        <ide>
            <cNF>12345678</cNF>
            <cUF>35</cUF>  <!-- Wrong order: cUF should come before cNF -->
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
        result = validator.validate_xml(invalid_xml)
        assert result.valid is False
        assert len(result.errors) > 0

    def test_empty_xml_returns_error(self, validator: SchemaValidator):
        """Test that empty XML returns validation error."""
        result = validator.validate_xml(b"")
        assert result.valid is False
        assert len(result.errors) > 0

    def test_non_xml_content_returns_error(self, validator: SchemaValidator):
        """Test that non-XML content returns validation error."""
        result = validator.validate_xml(b"not xml content")
        assert result.valid is False
        assert len(result.errors) > 0
