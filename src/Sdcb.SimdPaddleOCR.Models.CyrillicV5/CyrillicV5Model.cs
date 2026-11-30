using System;
using System.IO;
using System.Text;

namespace Sdcb.SimdPaddleOCR.Models.CyrillicV5;

/// <summary>
/// Embedded cyrillic_PP-OCRv5_mobile_rec (7.7 MB): PP-OCRv5 mobile text-line recognition (CTC) for Cyrillic-script languages: Russian, Ukrainian, Belarusian, Serbian, Bulgarian, Mongolian, Kazakh, Kyrgyz, Tajik, Macedonian, Tatar and more (+ English).
/// Recognition only: pair it with a text detector (for example the PP-OCRv6 detector of
/// Sdcb.SimdPaddleOCR.Models.ChineseV6Tiny).
/// The ONNX is the official PaddlePaddle ONNX export, embedded byte for byte; see <c>manifest.json</c> in the package.
/// </summary>
public static class CyrillicV5Model
{
    /// <summary>Official PaddleOCR model name.</summary>
    public const string Name = PaddleModelInfo.Name;

    /// <summary>Hugging Face repository the model comes from.</summary>
    public const string SourceRepository = PaddleModelInfo.SourceRepository;

    /// <summary>Pinned Hugging Face revision of <see cref="SourceRepository"/>.</summary>
    public const string SourceRevision = PaddleModelInfo.SourceRevision;

    /// <summary>SHA-256 (lowercase hex) of the embedded ONNX file.</summary>
    public const string Sha256 = PaddleModelInfo.Sha256;

    /// <summary>
    /// Opens a new read-only stream over the embedded ONNX model, positioned at the start; reading it
    /// forward once is enough. The caller disposes it.
    /// </summary>
    public static Stream OpenRead() => Open(Name + ".onnx");

    /// <summary>
    /// Opens the official <c>inference.yml</c> (preprocessing, postprocessing and labels), verbatim.
    /// The caller disposes it.
    /// </summary>
    public static Stream OpenInferenceConfig() => Open("inference.yml");

    /// <summary>
    /// Opens the CTC dictionary: output class 0 is blank, class i (1-based) is line i, and the last class is the space appended after the dictionary. UTF-8 without BOM, one entry per line, LF line endings, extracted verbatim
    /// from <c>PostProcess.character_dict</c> in <c>inference.yml</c>. The caller disposes it.
    /// </summary>
    public static Stream OpenDictionary() => Open("dict.txt");

    /// <summary>The dictionary entries of <see cref="OpenDictionary"/>, in order. An entry may be a single space.</summary>
    public static string[] ReadDictionary()
    {
        using StreamReader reader = new(OpenDictionary(), new UTF8Encoding(false));
        string text = reader.ReadToEnd();
        if (text.EndsWith("\n", StringComparison.Ordinal)) text = text.Substring(0, text.Length - 1);
        return text.Split('\n');
    }

    private static Stream Open(string resource) => typeof(CyrillicV5Model).Assembly.GetManifestResourceStream(
        PaddleModelInfo.ResourcePrefix + resource)
        ?? throw new InvalidOperationException($"Embedded resource {resource} was not found.");
}
