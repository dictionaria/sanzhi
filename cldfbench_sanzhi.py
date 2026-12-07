import pathlib

from pydictionaria.sfm_lib import Entry
from pydictionaria.dataset import Dataset as BaseDataset


def preprocess(entry):
    lc = entry.get('lc')
    if not lc:
        return entry

    new = Entry()
    for marker, content in entry:
        if marker == 'lc':
            continue
        if marker == 'lx':
            content = lc
        new.append((marker, content))
    return new


class Dataset(BaseDataset):
    dir = pathlib.Path(__file__).parent
    id = "sanzhi"

    def cmd_makecldf(self, args):
        with self.cldf_log() as cldf_log:
            tables = self.process_sfm(self.get_sfm(preprocessor=preprocess), cldf_log)
            tables.media = list(self.media_catalog.iter_media_rows(self.md.language.id))
            self.media_catalog.add_derived_media_references(tables.entries)
            self.media_catalog.add_derived_media_references(tables.senses)
            self.media_catalog.add_derived_media_references(tables.examples)

            self.make_schema(args.writer.cldf, tables)

            tables.ensure_required_columns(args.writer.cldf, cldf_log)
            tables.remove_senseless_entries(cldf_log)
        self.add_properties(args.writer.cldf)

        args.writer.objects['LanguageTable'] = [self.md.language_row()]
        tables.write(args.writer)
