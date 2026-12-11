"""Verify the immutable downloaded archive; safely extract into evidence/."""
import hashlib,json,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).parent
archive=ROOT/'evidence.zip'
dest=ROOT/'evidence'
dest.mkdir(exist_ok=True)
with zipfile.ZipFile(archive) as z:
    names=z.namelist()
    assert len(names)==len(set(names)), 'Duplicate archive entries'
    manifest=json.loads(z.read('evidence_manifest.json'))
    assert set(names)==set(manifest)|{'evidence_manifest.json'}
    for name in names:
        rel=PurePosixPath(name)
        assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in name
        target=(dest/Path(*rel.parts)).resolve()
        assert target.is_relative_to(dest.resolve())
        data=z.read(name)
        if name in manifest:
            entry=manifest[name]
            assert len(data)==entry['bytes']
            assert hashlib.sha256(data).hexdigest()==entry['sha256'],name
        if target.exists():
            assert target.read_bytes()==data, 'Refuse to overwrite different evidence: '+name
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
    result=dict(verified_files=len(manifest),archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
        archive_bytes=archive.stat().st_size,all_manifest_hashes_pass=True)
    (ROOT/'evidence_verification.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))
