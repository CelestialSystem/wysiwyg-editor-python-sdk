import os
import secrets
from .utils import Utils
from wand.image import Image

class File(object):

    defaultUploadOptions = {
        'fieldname': 'file',
        'validation': {
            'allowedExts': ['txt', 'pdf', 'doc'],
            'allowedMimeTypes': ['text/plain', 'application/msword', 'application/x-pdf', 'application/pdf']
        }
    }

    @staticmethod
    def upload(req, fileRoute, options = None):
        """
        File upload to disk.
        Parameters:
            req: framework adapter to http request. See BaseAdapter.
            fileRoute: string
            options: dict optional, see defaultUploadOptions attribute
        Return:
            dict: {link: 'linkPath'}
        """

        if options is None:
            options = File.defaultUploadOptions
        else:
            options = Utils.merge_dicts(File.defaultUploadOptions, options)

        # Get extension.
        filename = req.getFilename(options['fieldname']);
        extension = Utils.getExtension(filename)
        extension = '.' + extension if extension else ''

        # Generate new random name.
        routeFilename = fileRoute + secrets.token_hex(16) + extension

        fullNamePath = Utils.getServerPath() +  routeFilename

        req.saveFile(options['fieldname'], fullNamePath)

        # Check validation.
        if 'validation' in options:
            if not Utils.isValid(options['validation'], fullNamePath, req.getMimetype(options['fieldname'])):
                File.delete(routeFilename)
                raise Exception('File does not meet the validation.')

        # Check image resize.
        if 'resize' in options and options['resize'] is not None:
            with Image(filename=fullNamePath) as img:
                img.transform(resize=options['resize'])
                img.save(filename=fullNamePath)

        # build and send response.
        response = {}
        response['link'] = routeFilename
        return response

    @staticmethod
    def delete(src, folder = None):
        """
        Delete file from disk. Only a file inside the server path, or inside
        folder when it is given, is deleted; anything else is ignored.
        Parameters:
            src: string
            folder: string optional, the upload folder, e.g. '/public/'
        """

        serverPath = Utils.getServerPath()
        filePath = serverPath + src
        if not Utils.isInside(serverPath + (folder or ''), filePath):
            return
        try:
            os.remove(filePath)
        except OSError:
            pass