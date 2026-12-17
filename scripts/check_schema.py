from lxml import etree

schema_doc = etree.parse("schemas/leiauteNFe_v4.00.xsd")
root = schema_doc.getroot()
ns = {"xs": "http://www.w3.org/2001/XMLSchema"}

# Find the TNFe complexType
tnfe = root.findall('.//xs:complexType[@name="TNFe"]', ns)
print(f"Found {len(tnfe)} TNFe complexTypes")
for t in tnfe:
    print(etree.tostring(t, pretty_print=True).decode()[9000:12000])
