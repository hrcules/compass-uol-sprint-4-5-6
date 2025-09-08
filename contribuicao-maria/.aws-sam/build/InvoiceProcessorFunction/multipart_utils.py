# -*- coding: utf-8 -*-
from requests_toolbelt.multipart import decoder

def parse_multipart(body_bytes, content_type):
    files = []
    multipart_data = decoder.MultipartDecoder(body_bytes, content_type)

    for part in multipart_data.parts:
        disposition = part.headers.get(b'Content-Disposition', b'').decode()
        if 'filename=' in disposition:
            filename = disposition.split('filename=')[1].strip('"')
            file_content = part.content
            part_content_type = part.headers.get(b'Content-Type', b'application/octet-stream').decode()

            return {
                "filename": filename,
                "content": file_content,
                "content_type": part_content_type
            }