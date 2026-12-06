using System;
using System.Collections.Generic;
using System.IO;

namespace Sdcb.SimdPaddleOCR.Models.DocLayoutV4;

/// <summary>
/// Embedded PP-DocLayoutV4 (130.5 MB): document layout analysis: the same 25 region classes as PP-DocLayoutV3, one quadrilateral per region, reading order, and page deformation (roll, shear, perspective).
/// The ONNX is the official PaddlePaddle ONNX export, embedded byte for byte; see <c>manifest.json</c> in the package.
/// </summary>
public static class DocLayoutV4Model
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

    /// <summary>Class labels in output index order, from <c>inference.yml</c> (25 entries).</summary>
    public static IReadOnlyList<string> Labels { get; } = new[] { "abstract", "algorithm", "aside_text", "chart", "content", "display_formula", "doc_title", "figure_title", "footer", "footer_image", "footnote", "formula_number", "header", "header_image", "image", "inline_formula", "number", "paragraph_title", "reference", "reference_content", "seal", "table", "text", "vertical_text", "vision_footnote" };

    private static Stream Open(string resource) => typeof(DocLayoutV4Model).Assembly.GetManifestResourceStream(
        PaddleModelInfo.ResourcePrefix + resource)
        ?? throw new InvalidOperationException($"Embedded resource {resource} was not found.");
}
