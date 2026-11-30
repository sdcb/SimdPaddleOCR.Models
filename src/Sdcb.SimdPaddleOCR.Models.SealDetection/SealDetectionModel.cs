using System;
using System.IO;

namespace Sdcb.SimdPaddleOCR.Models.SealDetection;

/// <summary>
/// Embedded PP-OCRv4_mobile_seal_det (4.5 MB): seal (stamp) text detection: DB probability map for curved text on round / oval seals, decoded as polygons.
/// The ONNX is exported from the official Paddle model with paddle2onnx (no simplification; PaddlePaddle publishes no ONNX for it); see <c>manifest.json</c> in the package.
/// </summary>
public static class SealDetectionModel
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

    private static Stream Open(string resource) => typeof(SealDetectionModel).Assembly.GetManifestResourceStream(
        PaddleModelInfo.ResourcePrefix + resource)
        ?? throw new InvalidOperationException($"Embedded resource {resource} was not found.");
}
